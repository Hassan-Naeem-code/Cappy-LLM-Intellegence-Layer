#!/bin/bash

# Production Deployment Script for Cappy Intelligence Layer
# This script deploys the intelligence layer to production with all monitoring

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
NAMESPACE="cappy-intelligence"
IMAGE_TAG=${1:-latest}
DEPLOYMENT_TIMEOUT=600

echo -e "${BLUE}🚀 Starting Cappy Intelligence Layer Production Deployment${NC}"
echo -e "${BLUE}================================================${NC}"

# Check prerequisites
echo -e "${YELLOW}📋 Checking prerequisites...${NC}"

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}❌ kubectl is not installed${NC}"
    exit 1
fi

# Check if docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ docker is not installed${NC}"
    exit 1
fi

# Check if cluster is accessible
if ! kubectl cluster-info &> /dev/null; then
    echo -e "${RED}❌ Cannot connect to Kubernetes cluster${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"

# Create namespace if it doesn't exist
echo -e "${YELLOW}🏗️  Setting up namespace...${NC}"
kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

# Build Docker image
echo -e "${YELLOW}🔨 Building Docker image...${NC}"
docker build -t cappy-intelligence:$IMAGE_TAG .

# Tag for registry (if using external registry)
if [ ! -z "$DOCKER_REGISTRY" ]; then
    docker tag cappy-intelligence:$IMAGE_TAG $DOCKER_REGISTRY/cappy-intelligence:$IMAGE_TAG
    echo -e "${YELLOW}📤 Pushing to registry...${NC}"
    docker push $DOCKER_REGISTRY/cappy-intelligence:$IMAGE_TAG
fi

# Deploy storage components first
echo -e "${YELLOW}💾 Deploying storage components...${NC}"
kubectl apply -f k8s/storage.yaml

# Wait for storage to be ready
echo -e "${YELLOW}⏳ Waiting for storage components...${NC}"
kubectl wait --for=condition=Ready pod -l app=qdrant -n $NAMESPACE --timeout=300s
kubectl wait --for=condition=Ready pod -l app=redis -n $NAMESPACE --timeout=300s

# Deploy main application
echo -e "${YELLOW}🚀 Deploying Cappy Intelligence Layer...${NC}"

# Update image tag in deployment
sed -i.bak "s|cappy-intelligence:latest|cappy-intelligence:$IMAGE_TAG|g" k8s/cappy-api.yaml

# Apply deployment
kubectl apply -f k8s/cappy-api.yaml

# Wait for deployment to complete
echo -e "${YELLOW}⏳ Waiting for deployment to complete...${NC}"
kubectl rollout status deployment/cappy-api -n $NAMESPACE --timeout=${DEPLOYMENT_TIMEOUT}s

# Check if pods are running
READY_PODS=$(kubectl get pods -l app=cappy-api -n $NAMESPACE -o jsonpath='{.items[*].status.conditions[?(@.type=="Ready")].status}' | grep -o True | wc -l)
TOTAL_PODS=$(kubectl get pods -l app=cappy-api -n $NAMESPACE --no-headers | wc -l)

if [ "$READY_PODS" -eq "$TOTAL_PODS" ] && [ "$TOTAL_PODS" -gt 0 ]; then
    echo -e "${GREEN}✅ All pods are ready ($READY_PODS/$TOTAL_PODS)${NC}"
else
    echo -e "${RED}❌ Not all pods are ready ($READY_PODS/$TOTAL_PODS)${NC}"
    kubectl get pods -l app=cappy-api -n $NAMESPACE
    exit 1
fi

# Deploy monitoring stack
echo -e "${YELLOW}📊 Deploying monitoring stack...${NC}"
kubectl apply -f k8s/monitoring.yaml

# Health check
echo -e "${YELLOW}🏥 Running health checks...${NC}"
sleep 30  # Wait for service to stabilize

# Get service endpoint
SERVICE_IP=$(kubectl get service cappy-api-service -n $NAMESPACE -o jsonpath='{.spec.clusterIP}')
SERVICE_PORT=$(kubectl get service cappy-api-service -n $NAMESPACE -o jsonpath='{.spec.ports[0].port}')

# Port forward for health check (in background)
kubectl port-forward service/cappy-api-service -n $NAMESPACE 8001:8001 &
PORTFORWARD_PID=$!

sleep 5  # Wait for port forward to establish

# Health check
if curl -s -f http://localhost:8001/health > /dev/null; then
    echo -e "${GREEN}✅ Health check passed${NC}"
else
    echo -e "${RED}❌ Health check failed${NC}"
    kill $PORTFORWARD_PID 2>/dev/null || true
    exit 1
fi

# Kill port forward
kill $PORTFORWARD_PID 2>/dev/null || true

# Show deployment status
echo -e "${BLUE}📊 Deployment Status:${NC}"
echo -e "${BLUE}===================${NC}"

kubectl get deployments -n $NAMESPACE
echo ""
kubectl get services -n $NAMESPACE
echo ""
kubectl get pods -n $NAMESPACE

# Show endpoints
echo -e "${BLUE}🌐 Service Endpoints:${NC}"
echo -e "${BLUE}===================${NC}"

if command -v minikube &> /dev/null && minikube status &> /dev/null; then
    # Minikube setup
    MINIKUBE_IP=$(minikube ip)
    NODE_PORT=$(kubectl get service cappy-api-service -n $NAMESPACE -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null || echo "ClusterIP")
    
    if [ "$NODE_PORT" != "ClusterIP" ]; then
        echo -e "API: http://$MINIKUBE_IP:$NODE_PORT"
        echo -e "Health: http://$MINIKUBE_IP:$NODE_PORT/health"
        echo -e "Docs: http://$MINIKUBE_IP:$NODE_PORT/docs"
    else
        echo -e "Use 'kubectl port-forward service/cappy-api-service -n $NAMESPACE 8001:8001' to access"
    fi
else
    echo -e "Use 'kubectl port-forward service/cappy-api-service -n $NAMESPACE 8001:8001' to access"
fi

# Monitoring endpoints
echo -e "${BLUE}📊 Monitoring:${NC}"
echo -e "Prometheus: kubectl port-forward service/prometheus -n $NAMESPACE 9091:9090"
echo -e "Grafana: kubectl port-forward service/grafana -n $NAMESPACE 3000:3000"

# Performance test (optional)
read -p "Run performance test? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}🏃 Running basic performance test...${NC}"
    ./scripts/performance-test.sh
fi

# Cleanup
rm -f k8s/cappy-api.yaml.bak

echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo -e "${GREEN}=====================================${NC}"
echo -e "${GREEN}Cappy Intelligence Layer v2.0 is now running in production${NC}"
echo -e "${GREEN}Monitor the system using the provided endpoints above${NC}"