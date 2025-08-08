#!/usr/bin/env python3
"""
Multi-Agent Web Automation System Startup Script
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

def print_banner():
    """Print startup banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                Multi-Agent Web Automation System            ║
║                      Ready for Launch                       ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_requirements():
    """Check system requirements"""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python version 3.8+ required")
        return False
    print("✅ Python version check passed")
    
    # Check Node.js
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Node.js not found, please install Node.js 16+")
            return False
        print("✅ Node.js check passed")
    except FileNotFoundError:
        print("❌ Node.js not found, please install Node.js 16+")
        return False
    
    # Check Chrome browser
    try:
        if os.name == 'nt':  # Windows
            chrome_paths = [
                "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"
            ]
            chrome_found = any(os.path.exists(path) for path in chrome_paths)
        else:  # Linux/Mac
            result = subprocess.run(["which", "google-chrome"], capture_output=True)
            chrome_found = result.returncode == 0
            
        if not chrome_found:
            print("⚠️  Chrome browser not found, some features may not work")
        else:
            print("✅ Chrome browser check passed")
    except:
        print("⚠️  Unable to check Chrome browser")
    
    return True

def install_dependencies():
    """Install dependencies"""
    print("\n📦 Installing dependencies...")
    
    root_dir = Path(__file__).parent.parent
    
    # Install Python dependencies
    print("Installing Python dependencies...")
    backend_dir = root_dir / "backend"
    result = subprocess.run([
        sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
    ], cwd=backend_dir)
    
    if result.returncode != 0:
        print("❌ Python dependencies installation failed")
        return False
    
    # Install Node.js dependencies
    print("Installing Node.js dependencies...")
    frontend_dir = root_dir / "frontend"
    result = subprocess.run(["npm", "install"], cwd=frontend_dir)
    
    if result.returncode != 0:
        print("❌ Node.js dependencies installation failed")
        return False
    
    print("✅ Dependencies installation completed")
    return True

def start_backend():
    """Start backend service"""
    print("🚀 Starting backend service...")
    
    root_dir = Path(__file__).parent.parent
    backend_dir = root_dir / "backend"
    
    env = os.environ.copy()
    env["PYTHONPATH"] = str(backend_dir)
    
    backend_process = subprocess.Popen([
        sys.executable, "-m", "uvicorn", "main:app", 
        "--reload", "--host", "0.0.0.0", "--port", "8000"
    ], cwd=backend_dir, env=env)
    
    return backend_process

def start_frontend():
    """Start frontend service"""
    print("🎨 Starting frontend service...")
    
    root_dir = Path(__file__).parent.parent
    frontend_dir = root_dir / "frontend"
    
    frontend_process = subprocess.Popen([
        "npm", "run", "dev"
    ], cwd=frontend_dir)
    
    return frontend_process

def wait_for_services():
    """Wait for services to start"""
    print("\n⏳ Waiting for services to start...")
    
    import requests
    import time
    
    # Wait for backend to start
    backend_ready = False
    for i in range(30):  # Wait up to 30 seconds
        try:
            response = requests.get("http://localhost:8000/api/health", timeout=1)
            if response.status_code == 200:
                backend_ready = True
                break
        except:
            pass
        time.sleep(1)
        print(f"Waiting for backend to start... ({i+1}/30)")
    
    if backend_ready:
        print("✅ Backend service started")
    else:
        print("❌ Backend service startup timeout")
    
    # Give frontend some time to start
    time.sleep(5)
    print("✅ Frontend service should be ready")

def open_browser():
    """Open browser"""
    print("\n🌐 Opening browser...")
    
    import webbrowser
    try:
        webbrowser.open("http://localhost:3000")
        print("✅ Browser opened")
    except:
        print("❌ Cannot auto-open browser, please visit manually: http://localhost:3000")

def signal_handler(sig, frame):
    """Signal handler"""
    print("\n\n👋 Shutting down services...")
    sys.exit(0)

def main():
    """Main function"""
    print_banner()
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Check system requirements
    if not check_requirements():
        sys.exit(1)
    
    # Ask whether to install dependencies
    install_deps = input("\n📦 Install/update dependencies? (y/N): ").lower().strip()
    if install_deps in ['y', 'yes']:
        if not install_dependencies():
            sys.exit(1)
    
    print("\n🚀 Starting system...")
    
    try:
        # Start backend
        backend_process = start_backend()
        
        # Wait a bit for backend to start
        time.sleep(3)
        
        # Start frontend
        frontend_process = start_frontend()
        
        # Wait for services to start
        wait_for_services()
        
        # Open browser
        open_browser()
        
        print(f"""
╔══════════════════════════════════════════════════════════════╗
║                      System Started                         ║
║                                                              ║
║  Frontend: http://localhost:3000                            ║
║  Backend API: http://localhost:8000                         ║
║  API Docs: http://localhost:8000/docs                       ║
║                                                              ║
║  Press Ctrl+C to stop the system                           ║
╚══════════════════════════════════════════════════════════════╝
        """)
        
        # Wait for processes
        try:
            backend_process.wait()
        except KeyboardInterrupt:
            print("\n👋 Shutting down services...")
            backend_process.terminate()
            frontend_process.terminate()
            
            # Wait for processes to end
            backend_process.wait()
            frontend_process.wait()
            
            print("✅ System shut down")
    
    except Exception as e:
        print(f"❌ Startup failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()