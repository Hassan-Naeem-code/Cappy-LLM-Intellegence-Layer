#!/bin/bash

# Performance Testing Script for Cappy Intelligence Layer
# Tests the API endpoints under load

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
BASE_URL=${1:-"http://localhost:8001"}
CONCURRENT_USERS=${2:-10}
DURATION=${3:-30}  # seconds
RAMP_UP=${4:-5}    # seconds

echo -e "${BLUE}🏃 Starting Performance Test for Cappy Intelligence Layer${NC}"
echo -e "${BLUE}=======================================================${NC}"
echo -e "Base URL: $BASE_URL"
echo -e "Concurrent Users: $CONCURRENT_USERS"
echo -e "Duration: ${DURATION}s"
echo -e "Ramp-up: ${RAMP_UP}s"
echo ""

# Check if the service is accessible
echo -e "${YELLOW}🔍 Checking service availability...${NC}"
if ! curl -s -f "$BASE_URL/health" > /dev/null; then
    echo -e "${RED}❌ Service is not accessible at $BASE_URL${NC}"
    echo -e "${YELLOW}💡 Make sure the service is running and accessible${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Service is accessible${NC}"

# Test data
TEST_QUERIES=(
    "What is artificial intelligence?"
    "How does machine learning work?"
    "Explain neural networks"
    "What is the difference between AI and ML?"
    "How do transformers work in NLP?"
    "What is deep learning?"
    "Explain the concept of embeddings"
    "How does attention mechanism work?"
    "What is reinforcement learning?"
    "Describe convolutional neural networks"
)

# Create test directory
TEST_DIR="./performance_test_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$TEST_DIR"

echo -e "${YELLOW}📁 Test results will be saved to: $TEST_DIR${NC}"

# Function to run single query test
run_single_query() {
    local query="$1"
    local user_id="test_user_$RANDOM"
    
    local start_time=$(date +%s.%3N)
    
    local response=$(curl -s -w "%{http_code}" -X POST "$BASE_URL/query" \
        -H "Content-Type: application/json" \
        -d "{
            \"query\": \"$query\",
            \"user_id\": \"$user_id\"
        }")
    
    local end_time=$(date +%s.%3N)
    local duration=$(echo "$end_time - $start_time" | bc)
    local http_code="${response: -3}"
    
    echo "$duration,$http_code,$query" >> "$TEST_DIR/response_times.csv"
}

# Function to run concurrent users
run_load_test() {
    echo -e "${YELLOW}🚀 Starting load test...${NC}"
    
    # Initialize CSV file
    echo "duration,http_code,query" > "$TEST_DIR/response_times.csv"
    
    local end_time=$(($(date +%s) + DURATION))
    local pids=()
    
    # Start concurrent users
    for ((i=1; i<=CONCURRENT_USERS; i++)); do
        {
            while [ $(date +%s) -lt $end_time ]; do
                local query="${TEST_QUERIES[$((RANDOM % ${#TEST_QUERIES[@]}))]}"
                run_single_query "$query"
                sleep 0.1  # Small delay between requests
            done
        } &
        pids+=($!)
        
        # Ramp up gradually
        if [ $i -lt $CONCURRENT_USERS ]; then
            sleep $(echo "scale=2; $RAMP_UP / $CONCURRENT_USERS" | bc)
        fi
    done
    
    echo -e "${YELLOW}⏳ Running test for ${DURATION} seconds...${NC}"
    
    # Wait for all background processes
    for pid in "${pids[@]}"; do
        wait $pid
    done
    
    echo -e "${GREEN}✅ Load test completed${NC}"
}

# Function to analyze results
analyze_results() {
    echo -e "${YELLOW}📊 Analyzing results...${NC}"
    
    local csv_file="$TEST_DIR/response_times.csv"
    
    if [ ! -f "$csv_file" ]; then
        echo -e "${RED}❌ No results file found${NC}"
        return 1
    fi
    
    # Count total requests
    local total_requests=$(tail -n +2 "$csv_file" | wc -l)
    
    # Count successful requests (HTTP 200)
    local successful_requests=$(tail -n +2 "$csv_file" | grep ",200," | wc -l)
    
    # Count failed requests
    local failed_requests=$((total_requests - successful_requests))
    
    # Calculate success rate
    local success_rate=$(echo "scale=2; $successful_requests * 100 / $total_requests" | bc)
    
    # Calculate average response time (for successful requests)
    local avg_response_time=$(tail -n +2 "$csv_file" | grep ",200," | cut -d',' -f1 | \
        awk '{sum+=$1} END {if(NR>0) print sum/NR; else print 0}')
    
    # Calculate requests per second
    local rps=$(echo "scale=2; $total_requests / $DURATION" | bc)
    
    # Find min/max response times
    local min_time=$(tail -n +2 "$csv_file" | grep ",200," | cut -d',' -f1 | sort -n | head -1)
    local max_time=$(tail -n +2 "$csv_file" | grep ",200," | cut -d',' -f1 | sort -n | tail -1)
    
    # Generate report
    {
        echo "Cappy Intelligence Layer - Performance Test Report"
        echo "================================================="
        echo "Test Date: $(date)"
        echo "Base URL: $BASE_URL"
        echo "Concurrent Users: $CONCURRENT_USERS"
        echo "Test Duration: ${DURATION}s"
        echo ""
        echo "Results:"
        echo "--------"
        echo "Total Requests: $total_requests"
        echo "Successful Requests: $successful_requests"
        echo "Failed Requests: $failed_requests"
        echo "Success Rate: ${success_rate}%"
        echo "Requests/Second: $rps"
        echo ""
        echo "Response Times (successful requests only):"
        echo "-----------------------------------------"
        echo "Average: ${avg_response_time}s"
        echo "Minimum: ${min_time}s"
        echo "Maximum: ${max_time}s"
        echo ""
        echo "HTTP Status Code Distribution:"
        echo "-----------------------------"
        tail -n +2 "$csv_file" | cut -d',' -f2 | sort | uniq -c | while read count code; do
            echo "HTTP $code: $count requests"
        done
    } | tee "$TEST_DIR/performance_report.txt"
    
    echo -e "${GREEN}📋 Report saved to: $TEST_DIR/performance_report.txt${NC}"
}

# Function to test specific endpoints
test_endpoints() {
    echo -e "${YELLOW}🔍 Testing individual endpoints...${NC}"
    
    # Health endpoint
    echo -n "Health endpoint: "
    if curl -s -f "$BASE_URL/health" > /dev/null; then
        echo -e "${GREEN}✅ OK${NC}"
    else
        echo -e "${RED}❌ FAILED${NC}"
    fi
    
    # Stats endpoint
    echo -n "Stats endpoint: "
    if curl -s -f "$BASE_URL/stats" > /dev/null; then
        echo -e "${GREEN}✅ OK${NC}"
    else
        echo -e "${RED}❌ FAILED${NC}"
    fi
    
    # Metrics endpoint
    echo -n "Metrics endpoint: "
    if curl -s -f "$BASE_URL/metrics" > /dev/null; then
        echo -e "${GREEN}✅ OK${NC}"
    else
        echo -e "${RED}❌ FAILED${NC}"
    fi
    
    # Single query test
    echo -n "Query endpoint: "
    local response=$(curl -s -w "%{http_code}" -X POST "$BASE_URL/query" \
        -H "Content-Type: application/json" \
        -d '{"query": "Test query", "user_id": "test"}')
    local http_code="${response: -3}"
    
    if [ "$http_code" = "200" ]; then
        echo -e "${GREEN}✅ OK${NC}"
    else
        echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
    fi
}

# Main execution
main() {
    # Test individual endpoints first
    test_endpoints
    echo ""
    
    # Run load test
    run_load_test
    echo ""
    
    # Analyze results
    analyze_results
    echo ""
    
    echo -e "${GREEN}🎉 Performance testing completed!${NC}"
    echo -e "${YELLOW}📁 Results saved in: $TEST_DIR${NC}"
    
    # Show quick summary
    local report_file="$TEST_DIR/performance_report.txt"
    if [ -f "$report_file" ]; then
        echo -e "${BLUE}📊 Quick Summary:${NC}"
        grep -E "(Success Rate|Requests/Second|Average)" "$report_file"
    fi
}

# Check dependencies
if ! command -v bc &> /dev/null; then
    echo -e "${YELLOW}⚠️  Installing bc calculator...${NC}"
    if command -v apt-get &> /dev/null; then
        sudo apt-get update && sudo apt-get install -y bc
    elif command -v yum &> /dev/null; then
        sudo yum install -y bc
    elif command -v brew &> /dev/null; then
        brew install bc
    else
        echo -e "${RED}❌ Please install 'bc' calculator manually${NC}"
        exit 1
    fi
fi

# Run main function
main