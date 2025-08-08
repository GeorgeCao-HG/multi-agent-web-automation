# 🚀 Quick Start Guide

## Method 1: One-Click Start (Recommended)

```bash
cd multi-agent-web-automation
python scripts/start.py
```

The script will automatically:
- ✅ Check system requirements
- ✅ Ask if you want to install dependencies
- ✅ Start frontend and backend services
- ✅ Open browser

## Method 2: Manual Start

### 1. Install Dependencies
```bash
# Install all dependencies
npm run install:all

# Or install separately
cd frontend && npm install
cd ../backend && pip install -r requirements.txt
```

### 2. Start Services
```bash
# Start both frontend and backend
npm run dev

# Or start separately
npm run dev:backend  # Backend: http://localhost:8000
npm run dev:frontend # Frontend: http://localhost:3000
```

### 3. Access Application
- 🌐 Frontend: http://localhost:3000
- 🔧 Backend API: http://localhost:8000
- 📚 API Documentation: http://localhost:8000/docs

## Method 3: For Anaconda Users 🐍

### Step 1: Open Anaconda Prompt
- Start Menu → Search "Anaconda Prompt" → Open

### Step 2: Create New Environment
```bash
conda create -n web-automation python=3.9 nodejs -c conda-forge -y
conda activate web-automation
```

### Step 3: Navigate to Project Directory
```bash
cd C:\path\to\your\multi-agent-web-automation
```
*(Replace with your actual project path)*

### Step 4: Install Dependencies
```bash
npm install
cd frontend && npm install && cd ..
cd backend && pip install -r requirements.txt && cd ..
```

**If you encounter dependency conflicts, use minimal installation**:
```bash
cd backend && pip install -r requirements-minimal.txt && cd ..
```

### Step 5: Start System
```bash
npm run dev
```

---

## 🔧 Troubleshooting

### Port Conflicts
If ports 3000 or 8000 are occupied:

**Frontend (3000 conflict):**
```bash
cd frontend
npm run dev -- --port 3001
```

**Backend (8000 conflict):**
Edit `backend/main.py`, change line 241:
```python
uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)
```

### ChromeDriver Issues
If browser automation fails:

1. **Check Chrome version:**
   - Chrome → Settings → About Chrome
   - Note version number (e.g., 120.x.x.x)

2. **Download matching ChromeDriver:**
   - Visit: https://chromedriver.chromium.org/
   - Download version matching your Chrome
   - Extract to `backend/drivers/chromedriver.exe`

### Python Dependency Conflicts

**Issue 1: OpenAI Package Conflict**
```bash
pip install openai>=1.6.1
```

**Issue 2: Import Errors**
If you see `ImportError: attempted relative import beyond top-level package`:
```bash
cd backend
python main.py
```

Instead of using `python -m uvicorn main:app --reload`

**Issue 3: Missing Dependencies**
```bash
# Core packages
pip install fastapi uvicorn pydantic

# Computer vision (optional)
pip install opencv-python numpy
```

### Environment Issues

**Anaconda Users:**
```bash
# Ensure correct environment
conda activate web-automation

# Check Python environment
python --version
which python

# Verify packages
pip list | grep fastapi
pip list | grep opencv
```

**Node.js Issues:**
```bash
# Check Node.js version (requires 16+)
node --version

# Clear npm cache if needed
npm cache clean --force
```

### Import Error Solutions

**If you see import errors when running the backend:**

1. **Create test script** (`backend/test_imports.py`):
```python
import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__))))

try:
    from agents.agent_system import AgentSystem
    from workflow.executor import WorkflowExecutor
    from models.workflow import WorkflowNode, WorkflowEdge, ExecuteWorkflowRequest
    print("All core modules imported successfully!")
    print("Python environment seems correctly set up for the backend.")
except ImportError as e:
    print(f"ImportError: {e}")
    print("Some modules could not be imported. Please check your Python environment and dependencies.")
    print("Ensure you have activated the correct conda environment and installed all packages from requirements.txt.")
```

2. **Run test:**
```bash
cd backend
python test_imports.py
```

3. **If successful, run the main app:**
```bash
python main.py
```

---

## ✨ Success Indicators

When everything is working correctly, you should see:

**Backend (Terminal 1):**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
```

**Frontend (Terminal 2):**
```
  Local:   http://localhost:3000/
  Network: http://192.168.x.x:3000/
  ready - started server on 0.0.0.0:3000
```

**Browser:**
- Multi-Agent Web Automation System interface loads
- Computer Vision status indicator appears in header
- Workflow builder canvas is interactive

---

## 🛠️ Next Steps

1. **Configure OpenAI API** (Optional but recommended):
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```

2. **Test Computer Vision**:
   - Check status indicator in header
   - Green = Full functionality
   - Yellow = Partial functionality  
   - Red = Basic functionality only

3. **Build Your First Workflow**:
   - Drag nodes from the panel
   - Connect them with edges
   - Click "Execute Workflow"

4. **Advanced Configuration**:
   - Edit agent parameters in nodes
   - Configure task URLs and goals
   - Monitor execution logs

---

## 📞 Need Help?

- **Import Issues**: Run `python test_imports.py` in backend folder
- **Port Conflicts**: Use different ports as shown above
- **Dependency Problems**: Try `requirements-minimal.txt`
- **Environment Issues**: Ensure correct conda environment is activated

The system is designed to be resilient - even if some components fail, basic functionality should still work!