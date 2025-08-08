# 🧪 Complete Testing Guide - Laptop Edition

## 📋 Pre-Test Setup

### System Requirements Check
```bash
# Check Node.js (requires 16+)
node --version

# Check Python (requires 3.8+)
python --version
# or
python3 --version

# Check Chrome browser
google-chrome --version  # Linux
# Windows/Mac: Open Chrome -> Help -> About Google Chrome
```

## 🚀 Step 1: Basic Installation Testing

### 1. Clone and Enter Project Directory
```bash
cd multi-agent-web-automation
```

### 2. Install Dependencies (Step by Step)
```bash
# Install Node.js root dependencies
npm install

# Install frontend dependencies
cd frontend
npm install
cd ..

# Install Python backend dependencies
cd backend
pip install -r requirements.txt
cd ..
```

**If installation encounters errors**:
- Python virtual environment (recommended):
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

cd backend
pip install -r requirements.txt
```

## 🧪 Step 2: Minimal Functionality Testing

### Test 1: Backend Basic Functionality
```bash
cd backend
python main.py
```

**Expected Result**:
```
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Test API**:
```bash
# Open a new terminal window
curl http://localhost:8000/api/health

# Expected response:
{"status":"healthy","timestamp":"2024-..."}
```

### Test 2: Frontend Basic Functionality
```bash
# Keep backend running, open new terminal
cd frontend
npm run dev
```

**Expected Result**:
```
  VITE v5.0.8  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

**Access Test**:
Open browser and visit `http://localhost:3000`

## 🎯 Step 3: Functional Module Testing

### Test 3: Computer Vision Status Check
In browser, visit: `http://localhost:8000/api/vision/status`

**Expected Result**:
```json
{
  "available": true/false,
  "opencv_installed": true/false,
  "tesseract_available": true/false,
  "performance_level": "high/medium/low/disabled"
}
```

### Test 4: Agents List
Visit: `http://localhost:8000/api/agents`

**Expected Result**: Display list of 6 agents

### Test 5: Frontend Interface Testing
At `http://localhost:3000` check:
- ✅ Left node panel
- ✅ Central workflow canvas  
- ✅ Right execution panel
- ✅ Top-right computer vision status indicator

## 🔧 Step 4: End-to-End Workflow Testing

### Simple Test Case: Visit Baidu Search

1. **Create Task Node**:
   - Click "Add Node" → Select "Task Node"
   - Configure:
     - URL: `https://www.baidu.com`
     - Goal: `Find search box`
     - Task Type: `Navigation task`

2. **Add Agent Node**:
   - Add "Agent Node"
   - Select agent type: `element_selector` (use basic version first)
   - Model: `gpt-4o-mini`

3. **Connect Nodes**:
   - Drag from Task Node to Agent Node with mouse

4. **Execute Test**:
   - Click "Execute Workflow"
   - Observe execution logs on the right

**Expected Result**:
```
Starting workflow execution...
Found 2 nodes
Found 1 connection
Executing node: Task Node
Executing node: Agent Node
Workflow execution completed
```

## 🔍 Step 5: Advanced Functionality Testing

### If Computer Vision Available, Test Hybrid Detection:

1. **Create Enhanced Workflow**:
   - Task Node: URL = `https://www.google.com`
   - Agent Node: Type = `hybrid_element_selector` ⭐
   
2. **Observe Differences**:
   - Check if screenshots are generated
   - Compare number of detected elements
   - Observe confidence scores

### OpenAI API Testing (Optional):

1. **Set API Key**:
```bash
export OPENAI_API_KEY=your_api_key_here
```

2. **Restart backend** and retest
3. **Observe LLM Enhancement Effects**

## 🐛 Troubleshooting Guide

### Common Issues and Solutions

#### 1. Port Conflicts
```bash
# If port 3000 is occupied
cd frontend
npm run dev -- --port 3001

# If port 8000 is occupied  
cd backend
python -m uvicorn main:app --reload --port 8001
```

#### 2. ChromeDriver Issues
```bash
# Check ChromeDriver
chromedriver --version

# If error occurs, auto-download:
pip install webdriver-manager

# Or manual download:
# https://chromedriver.chromium.org/
```

#### 3. Computer Vision Library Installation Failure
```bash
# Minimal installation
pip install opencv-python-headless numpy

# If still fails, skip computer vision functionality
# System will automatically fallback to DOM parsing mode
```

#### 4. Permission Issues
```bash
# Linux/Mac use sudo
sudo pip install -r requirements.txt

# Or use user installation
pip install --user -r requirements.txt
```

#### 5. Insufficient Memory
```bash
# Reduce concurrent execution count
export MAX_CONCURRENT_EXECUTIONS=1

# Close other applications
# Use headless mode:
export BROWSER_HEADLESS=true
```

## 📊 Test Results Evaluation

### Success Criteria:

**Basic Functionality**:
- ✅ Backend API responds normally
- ✅ Frontend interface loads completely
- ✅ Can create and connect nodes
- ✅ Workflow can execute and return logs

**Advanced Functionality**:
- ✅ Browser can automatically open web pages
- ✅ Can detect web page elements
- ✅ Computer vision status displays correctly

**Premium Functionality**:
- ✅ Hybrid detection works normally
- ✅ LLM enhancement functionality available
- ✅ Complex workflows execute successfully

### Performance Benchmarks:

| Operation | Expected Time | Notes |
|-----------|---------------|-------|
| Start Backend | <10 seconds | Including dependency loading |
| Start Frontend | <5 seconds | Vite hot start |
| Simple Workflow | <30 seconds | Including browser startup |
| Complex Workflow | <60 seconds | Including LLM calls |

## 🎯 Recommended Testing Sequence

### First Test (30 minutes):
1. Install dependencies (10 minutes)
2. Start system (5 minutes)  
3. Basic functionality testing (10 minutes)
4. Simple workflow testing (5 minutes)

### Deep Testing (1 hour):
1. Computer vision functionality testing (20 minutes)
2. Complex workflow testing (20 minutes)
3. Performance and stability testing (20 minutes)

### Stress Testing (Optional):
1. Multiple workflows concurrent execution
2. Long-running testing
3. Error recovery testing

## 📞 Getting Help

If you encounter issues:
1. Check terminal error messages
2. View browser developer tools console
3. Refer to troubleshooting section
4. Record specific error information

## 🎉 Testing Successful!

If all basic tests pass, congratulations! Your system is working properly.

**Next Steps**:
- Try more complex websites
- Explore different agent combinations
- Create custom workflow templates