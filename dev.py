"""
Development and Production Deployment Guide for Cappy
"""

# Development Start Script
import subprocess
import sys
import os
import time
from pathlib import Path

def run_command(command, cwd=None, background=False):
    """Run a command and handle errors"""
    try:
        if background:
            return subprocess.Popen(command, shell=True, cwd=cwd)
        else:
            result = subprocess.run(command, shell=True, cwd=cwd, check=True, capture_output=True, text=True)
            return result
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error output: {e.stderr}")
        return None

def main():
    print("🚀 Starting Cappy Development Environment")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("docker-compose.yml").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Start databases
    print("🗄️ Starting databases...")
    docker_result = run_command("docker-compose up -d")
    if docker_result is None:
        print("❌ Failed to start databases. Make sure Docker is running.")
        sys.exit(1)
    
    print("⏳ Waiting for databases to be ready...")
    time.sleep(10)
    
    # Start backend
    print("🐍 Starting backend...")
    backend_process = run_command(
        "source venv/bin/activate && uvicorn main:app --reload --host 0.0.0.0 --port 8000",
        cwd="backend",
        background=True
    )
    
    if backend_process is None:
        print("❌ Failed to start backend")
        sys.exit(1)
    
    # Wait a moment for backend to start
    time.sleep(3)
    
    # Start frontend
    print("⚛️ Starting frontend...")
    frontend_process = run_command(
        "npm run dev",
        cwd="frontend", 
        background=True
    )
    
    if frontend_process is None:
        print("❌ Failed to start frontend")
        backend_process.terminate()
        sys.exit(1)
    
    print("")
    print("🎉 Cappy is now running!")
    print("=" * 50)
    print("📱 Frontend: http://localhost:3000")
    print("🔧 Backend API: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("🗄️ Neo4j Browser: http://localhost:7474")
    print("🔍 Qdrant Console: http://localhost:6333/dashboard")
    print("")
    print("Press Ctrl+C to stop all services")
    
    try:
        # Keep the script running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping services...")
        backend_process.terminate()
        frontend_process.terminate()
        run_command("docker-compose down")
        print("✅ All services stopped")

if __name__ == "__main__":
    main()