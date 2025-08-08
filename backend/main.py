from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import json
import uvicorn
from datetime import datetime

from agents.agent_system import AgentSystem
from workflow.executor import WorkflowExecutor
from models.workflow import WorkflowNode, WorkflowEdge, ExecuteWorkflowRequest

app = FastAPI(title="Multi-Agent Web Automation System", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
agent_system = AgentSystem()
workflow_executor = WorkflowExecutor(agent_system)
current_execution = None

class HealthResponse(BaseModel):
    status: str
    timestamp: str

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat()
    )

@app.post("/api/execute")
async def execute_workflow(request: ExecuteWorkflowRequest):
    """Execute workflow"""
    global current_execution
    
    if current_execution and current_execution.get("running"):
        raise HTTPException(status_code=400, detail="Workflow is currently running")
    
    current_execution = {"running": True}
    
    async def generate_logs():
        try:
            yield f"data: {json.dumps({'message': 'Starting workflow parsing...'})}\n\n"
            
            # Validate workflow
            if not request.nodes:
                yield f"data: {json.dumps({'message': 'Error: Workflow is empty'})}\n\n"
                return
            
            yield f"data: {json.dumps({'message': f'Found {len(request.nodes)} nodes'})}\n\n"
            yield f"data: {json.dumps({'message': f'Found {len(request.edges)} connections'})}\n\n"
            
            # Execute workflow
            async for log_message in workflow_executor.execute_workflow(request.nodes, request.edges):
                yield f"data: {json.dumps({'message': log_message})}\n\n"
                await asyncio.sleep(0.1)  # Prevent too fast output
                
        except Exception as e:
            yield f"data: {json.dumps({'message': f'Execution error: {str(e)}'})}\n\n"
        finally:
            current_execution["running"] = False
            yield f"data: {json.dumps({'message': 'Workflow execution completed'})}\n\n"
    
    return StreamingResponse(
        generate_logs(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )

@app.post("/api/stop")
async def stop_execution():
    """Stop workflow execution"""
    global current_execution
    
    if current_execution:
        current_execution["running"] = False
        workflow_executor.stop()
        return {"message": "Workflow execution stopped"}
    
    return {"message": "No workflow is currently running"}

@app.get("/api/agents")
async def get_available_agents():
    """Get available agents list"""
    return {
        "agents": [
            {
                "id": "element_selector",
                "name": "Element Selector",
                "description": "Extract relevant interactive elements from web pages",
                "capabilities": ["html_parsing", "element_filtering"]
            },
            {
                "id": "hybrid_element_selector",
                "name": "Hybrid Element Selector", 
                "description": "Advanced element detection combining DOM parsing and computer vision",
                "capabilities": ["html_parsing", "computer_vision", "hybrid_detection", "fallback_positioning"]
            },
            {
                "id": "vision_agent",
                "name": "Vision Agent",
                "description": "Visual element detection and analysis based on screenshots", 
                "capabilities": ["computer_vision", "image_analysis", "visual_element_detection", "layout_analysis"]
            },
            {
                "id": "action_selector", 
                "name": "Action Selector",
                "description": "Select the most appropriate action based on objectives",
                "capabilities": ["action_planning", "decision_making"]
            },
            {
                "id": "action_formatter",
                "name": "Action Formatter", 
                "description": "Format actions into executable structures",
                "capabilities": ["action_formatting", "validation"]
            },
            {
                "id": "monitor",
                "name": "Monitor",
                "description": "Monitor execution process and handle errors",
                "capabilities": ["monitoring", "error_handling", "logging"]
            }
        ]
    }

@app.get("/api/workflow/status")
async def get_workflow_status():
    """Get workflow execution status"""
    return {
        "running": current_execution.get("running", False) if current_execution else False,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/vision/status")
async def get_vision_status():
    """Get computer vision capabilities status"""
    
    def check_opencv():
        try:
            import cv2
            return True
        except ImportError:
            return False
    
    def check_tesseract():
        try:
            import pytesseract
            # Try to run tesseract command
            pytesseract.get_tesseract_version()
            return True
        except:
            return False
    
    def check_easyocr():
        try:
            import easyocr
            return True
        except ImportError:
            return False
    
    def check_numpy():
        try:
            import numpy
            return True
        except ImportError:
            return False
    
    opencv_installed = check_opencv()
    tesseract_available = check_tesseract()
    easyocr_available = check_easyocr()
    numpy_available = check_numpy()
    
    # Calculate performance level
    if opencv_installed and numpy_available:
        if tesseract_available and easyocr_available:
            performance_level = "high"
        elif tesseract_available or easyocr_available:
            performance_level = "medium"
        else:
            performance_level = "low"
    else:
        performance_level = "disabled"
    
    available = opencv_installed and numpy_available
    
    return {
        "available": available,
        "opencv_installed": opencv_installed,
        "tesseract_available": tesseract_available,
        "easyocr_available": easyocr_available,
        "numpy_available": numpy_available,
        "performance_level": performance_level,
        "capabilities": {
            "basic_vision": opencv_installed,
            "ocr_text_recognition": tesseract_available or easyocr_available,
            "advanced_image_processing": opencv_installed and numpy_available,
            "hybrid_detection": available
        },
        "recommendations": get_vision_recommendations(
            opencv_installed, tesseract_available, easyocr_available, numpy_available
        )
    }

def get_vision_recommendations(opencv: bool, tesseract: bool, easyocr: bool, numpy: bool) -> List[str]:
    """Get computer vision capability recommendations"""
    recommendations = []
    
    if not opencv:
        recommendations.append("Install OpenCV: pip install opencv-python")
    
    if not numpy:
        recommendations.append("Install NumPy: pip install numpy")
    
    if not tesseract and not easyocr:
        recommendations.append("Install OCR library for text recognition: pip install pytesseract or pip install easyocr")
    
    if opencv and numpy:
        if not tesseract and not easyocr:
            recommendations.append("Recommend installing OCR library for better text recognition capabilities")
        else:
            recommendations.append("Computer vision fully configured, recommend using hybrid element selector")
    
    return recommendations

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)