import json
import asyncio
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from enum import Enum

from .base_agent import BaseAgent

class ExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"

class MonitorAgent(BaseAgent):
    """Monitor Agent - Monitor execution process and handle errors"""
    
    def __init__(self, agent_id: str, config):
        super().__init__(agent_id, config)
        self.execution_history = []
        self.current_execution = None
        self.metrics = {
            "total_executions": 0,
            "successful_executions": 0,
            "failed_executions": 0,
            "average_execution_time": 0,
            "error_patterns": {}
        }
    
    def get_system_prompt(self) -> str:
        return """You are a professional monitoring agent.

Your tasks are:
1. Monitor workflow execution process
2. Detect and handle execution errors
3. Provide real-time status feedback
4. Generate execution reports and recommendations
5. Optimize execution strategies

Monitoring scope:
- Action execution status
- Page response time
- Element availability
- Error types and frequency
- Execution efficiency metrics

Output format:
{
    "status": "monitoring|alert|report",
    "execution_id": "Execution ID",
    "current_step": 3,
    "total_steps": 5,
    "progress": 60,
    "alerts": [
        {
            "level": "info|warning|error|critical",
            "message": "Alert message",
            "timestamp": "Timestamp",
            "action_step": 2,
            "suggested_action": "Suggested action"
        }
    ],
    "metrics": {
        "execution_time": 15.5,
        "success_rate": 0.85,
        "error_count": 2,
        "performance_score": 0.78
    },
    "recommendations": ["Optimization recommendations list"]
}

Please monitor continuously and report abnormal situations promptly."""

    async def execute(self, input_data: Any, context: Dict[str, Any]) -> Any:
        """Execute monitoring task"""
        try:
            monitor_type = input_data.get("type", "status_check")
            
            if monitor_type == "start_monitoring":
                return await self.start_monitoring(input_data, context)
            elif monitor_type == "log_action":
                return await self.log_action(input_data, context)
            elif monitor_type == "status_check":
                return await self.check_status(input_data, context)
            elif monitor_type == "handle_error":
                return await self.handle_error(input_data, context)
            elif monitor_type == "generate_report":
                return await self.generate_report(input_data, context)
            else:
                return {"error": f"Unknown monitoring type: {monitor_type}"}
            
        except Exception as e:
            self.log(f"Monitoring execution failed: {str(e)}", "error")
            return {"error": f"Monitoring execution failed: {str(e)}"}
    
    async def start_monitoring(self, input_data: Dict, context: Dict) -> Dict:
        """Start monitoring execution"""
        execution_plan = input_data.get("execution_plan", {})
        
        self.current_execution = {
            "id": execution_plan.get("id", f"exec_{datetime.now().strftime('%Y%m%d_%H%M%S')}"),
            "start_time": datetime.now(),
            "current_step": 0,
            "total_steps": execution_plan.get("actions", []) and len(execution_plan["actions"]) or 0,
            "status": ExecutionStatus.RUNNING,
            "alerts": [],
            "actions_log": [],
            "metrics": {
                "execution_time": 0,
                "success_rate": 0,
                "error_count": 0
            }
        }
        
        self.log(f"Started monitoring execution: {self.current_execution['id']}")
        
        return {
            "status": "monitoring",
            "execution_id": self.current_execution["id"],
            "message": "Monitoring started",
            "total_steps": self.current_execution["total_steps"]
        }
    
    async def check_status(self, input_data: Dict, context: Dict) -> Dict:
        """Check execution status"""
        if not self.current_execution:
            return {
                "status": "idle",
                "message": "No task currently executing"
            }
        
        # Update execution time
        elapsed_time = (datetime.now() - self.current_execution["start_time"]).total_seconds()
        self.current_execution["metrics"]["execution_time"] = elapsed_time
        
        # Calculate progress
        progress = (self.current_execution["current_step"] / max(self.current_execution["total_steps"], 1)) * 100
        
        # Generate status report
        status_report = {
            "status": "monitoring",
            "execution_id": self.current_execution["id"],
            "current_step": self.current_execution["current_step"],
            "total_steps": self.current_execution["total_steps"],
            "progress": round(progress, 1),
            "execution_status": self.current_execution["status"].value,
            "alerts": self.current_execution["alerts"][-5:],  # Latest 5 alerts
            "metrics": self.current_execution["metrics"]
        }
        
        # Check if alerts need to be issued
        alerts = self.check_for_alerts(elapsed_time)
        if alerts:
            status_report["new_alerts"] = alerts
        
        return status_report
    
    async def log_action(self, input_data: Dict, context: Dict) -> Dict:
        """Log action execution result"""
        if not self.current_execution:
            return {"error": "No active execution session"}
        
        action_step = input_data.get("step", 0)
        action_result = input_data.get("action_result", {})
        
        # Update current step
        if action_step > self.current_execution["current_step"]:
            self.current_execution["current_step"] = action_step
        
        # Log action details
        action_log = {
            "step": action_step,
            "timestamp": datetime.now().isoformat(),
            "result": action_result,
            "success": action_result.get("success", False),
            "duration": action_result.get("duration", 0)
        }
        
        self.current_execution["actions_log"].append(action_log)
        
        if action_result.get("success", False):
            self.log(f"Action {action_step} executed successfully")
            
            # Update metrics
            total_actions = len(self.current_execution["actions_log"])
            successful_actions = sum(1 for log in self.current_execution["actions_log"] if log["success"])
            self.current_execution["metrics"]["success_rate"] = successful_actions / total_actions
            
        else:
            self.log(f"Action {action_step} execution failed: {action_result.get('error')}", "error")
            self.current_execution["metrics"]["error_count"] += 1
            
            # Generate error alert
            alert = {
                "level": "error",
                "message": f"Step {action_step} execution failed",
                "timestamp": datetime.now().isoformat(),
                "action_step": action_step,
                "error": action_result.get("error", "Unknown error"),
                "suggested_action": "Check element selectors or retry"
            }
            self.current_execution["alerts"].append(alert)
        
        # Update success rate
        total_actions = len(self.current_execution["actions_log"])
        successful_actions = sum(1 for log in self.current_execution["actions_log"] if log["success"])
        if total_actions > 0:
            self.current_execution["metrics"]["success_rate"] = successful_actions / total_actions
        
        return {
            "logged": True,
            "step": action_step,
            "current_success_rate": self.current_execution["metrics"]["success_rate"]
        }
    
    async def handle_error(self, input_data: Dict, context: Dict) -> Dict:
        """Handle execution errors"""
        error_type = input_data.get("error_type", "unknown")
        error_message = input_data.get("error_message", "")
        action_step = input_data.get("step", 0)
        
        self.log(f"Handling error: {error_type} - {error_message}")
        
        # Analyze error type and provide suggestions
        recovery_strategy = self.analyze_error_and_suggest_recovery(error_type, error_message)
        
        # Record error pattern
        if error_type not in self.metrics["error_patterns"]:
            self.metrics["error_patterns"][error_type] = 0
        self.metrics["error_patterns"][error_type] += 1
        
        # Generate error alert
        alert = {
            "level": "error",
            "message": f"Error in step {action_step}: {error_message}",
            "timestamp": datetime.now().isoformat(),
            "error_type": error_type,
            "recovery_strategy": recovery_strategy
        }
        
        if self.current_execution:
            self.current_execution["alerts"].append(alert)
        
        return {
            "error_handled": True,
            "recovery_strategy": recovery_strategy,
            "alert_generated": True
        }
    
    def analyze_error_and_suggest_recovery(self, error_type: str, error_message: str) -> Dict:
        """Analyze error and suggest recovery strategy"""
        
        # Common error patterns and recovery strategies
        error_strategies = {
            "element_not_found": {
                "description": "Element not found",
                "suggestions": [
                    "Wait longer for page to load",
                    "Check if selector is correct",
                    "Try alternative selection strategy"
                ],
                "severity": "medium",
                "retry_recommended": True
            },
            "timeout": {
                "description": "Operation timeout",
                "suggestions": [
                    "Increase timeout duration",
                    "Check network connection",
                    "Simplify operation steps"
                ],
                "severity": "medium",
                "retry_recommended": True
            },
            "page_load_error": {
                "description": "Page not loaded correctly",
                "suggestions": [
                    "Refresh page",
                    "Check if URL is correct",
                    "Wait for page to fully load"
                ],
                "severity": "high",
                "retry_recommended": True
            },
            "permission_denied": {
                "description": "Permission denied",
                "suggestions": [
                    "Check user permissions",
                    "Try logging in",
                    "Contact administrator"
                ],
                "severity": "high",
                "retry_recommended": False
            }
        }
        
        strategy = error_strategies.get(error_type, {
            "description": "Unknown error",
            "suggestions": ["Check detailed error information", "Try re-executing"],
            "severity": "medium",
            "retry_recommended": True
        })
        
        # Use LLM for more detailed error analysis (if available)
        if self.client:
            try:
                prompt = f"""
Error type: {error_type}
Error message: {error_message}

Please analyze this error and provide specific recovery suggestions. Consider:
1. Root cause of the error
2. Possible solutions
3. Preventive measures
4. Whether execution can continue

Please return suggestions in JSON format.
                """
                # Here we could parse LLM response to enhance strategy
                pass
            except Exception as e:
                self.log(f"LLM error analysis failed: {str(e)}", "warning")
        
        return strategy
    
    def check_for_alerts(self, elapsed_time: float) -> List[Dict]:
        """Check if alerts need to be issued"""
        alerts = []
        
        # Check if execution time is too long
        if elapsed_time > 300:  # 5 minutes
            alerts.append({
                "level": "warning",
                "message": "Execution time too long, possible performance issues",
                "timestamp": datetime.now().isoformat(),
                "suggested_action": "Check network connection or simplify operations"
            })
        
        # Check if error rate is too high
        if self.current_execution and self.current_execution["metrics"]["error_count"] > 5:
            alerts.append({
                "level": "critical",
                "message": "Too many errors, recommend stopping execution",
                "timestamp": datetime.now().isoformat(),
                "suggested_action": "Check workflow configuration or website status"
            })
        
        # Check if success rate is too low
        if (self.current_execution and 
            len(self.current_execution["actions_log"]) > 3 and
            self.current_execution["metrics"]["success_rate"] < 0.5):
            success_rate = self.current_execution["metrics"]["success_rate"]
            alerts.append({
                "level": "warning",
                "message": f"Low success rate ({success_rate:.1%})",
                "timestamp": datetime.now().isoformat(),
                "suggested_action": "Check element selectors or website changes"
            })
        
        return alerts
    
    async def generate_report(self, input_data: Dict = None, context: Dict = None) -> Dict:
        """Generate execution report"""
        if not self.current_execution:
            return {"error": "No execution data available"}
        
        # Mark execution as completed
        self.current_execution["status"] = ExecutionStatus.SUCCESS
        end_time = datetime.now()
        total_duration = (end_time - self.current_execution["start_time"]).total_seconds()
        self.current_execution["metrics"]["execution_time"] = total_duration
        
        # Update global metrics
        self.metrics["total_executions"] += 1
        if self.current_execution["metrics"]["success_rate"] > 0.5:
            self.metrics["successful_executions"] += 1
        else:
            self.metrics["failed_executions"] += 1
        
        # Calculate average execution time
        total_time = (self.metrics["average_execution_time"] * (self.metrics["total_executions"] - 1) + 
                     total_duration)
        self.metrics["average_execution_time"] = total_time / self.metrics["total_executions"]
        
        # Generate report
        report = {
            "execution_id": self.current_execution["id"],
            "start_time": self.current_execution["start_time"].isoformat(),
            "end_time": end_time.isoformat(),
            "duration": total_duration,
            "total_steps": self.current_execution["total_steps"],
            "completed_steps": self.current_execution["current_step"],
            "success_rate": self.current_execution["metrics"]["success_rate"],
            "error_count": self.current_execution["metrics"]["error_count"],
            "alerts_generated": len(self.current_execution["alerts"]),
            "actions_log": self.current_execution["actions_log"],
            "recommendations": self.generate_recommendations(),
            "summary": {
                "status": "completed",
                "overall_success": self.current_execution["metrics"]["success_rate"] > 0.7,
                "performance_score": min(1.0, self.current_execution["metrics"]["success_rate"] * 
                                       (1 - self.current_execution["metrics"]["error_count"] / 10))
            }
        }
        
        # Save to execution history
        self.execution_history.append(report)
        
        # Reset current execution
        self.current_execution = None
        
        return report
    
    def generate_recommendations(self) -> List[str]:
        """Generate optimization recommendations"""
        recommendations = []
        
        if self.current_execution["metrics"]["error_count"] > 2:
            recommendations.append("Check and optimize element selectors to reduce error rate")
        
        if self.current_execution["metrics"]["execution_time"] > 120:
            recommendations.append("Consider optimizing operation sequence to improve execution efficiency")
        
        # Recommendations based on error patterns
        if self.metrics["error_patterns"]:
            most_common_error = max(self.metrics["error_patterns"].items(), key=lambda x: x[1])
            if most_common_error[1] > 2:
                top_error = most_common_error[0]
                recommendations.append(f"Focus on resolving '{top_error}' type errors")
        
        return recommendations