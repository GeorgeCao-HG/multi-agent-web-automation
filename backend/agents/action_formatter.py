import json
import re
from typing import Any, Dict, List
from datetime import datetime

from .base_agent import BaseAgent

class ActionFormatterAgent(BaseAgent):
    """Action Formatter Agent - Format operations into executable structured format"""
    
    def get_system_prompt(self) -> str:
        return """You are a professional action formatter agent.

Your tasks are:
1. Receive action sequences and validate their completeness
2. Format actions into standard executable format
3. Add necessary validation and error handling logic
4. Optimize execution efficiency of action sequences

Standardized executable action format:
{
    "execution_plan": {
        "id": "Execution plan ID",
        "timestamp": "Creation time",
        "total_actions": 5,
        "estimated_duration": 30,
        "actions": [
            {
                "step": 1,
                "action_id": "action_1",
                "type": "click|input|select|navigate|wait|scroll|screenshot",
                "target": {
                    "selector": "CSS selector",
                    "element_id": "Element ID",
                    "xpath": "XPath selector (optional)",
                    "text_content": "Element text (for validation)"
                },
                "operation": {
                    "method": "Specific execution method",
                    "parameters": {
                        "value": "Operation value",
                        "timeout": 5000,
                        "retry_count": 3
                    }
                },
                "validation": {
                    "pre_conditions": ["Pre-execution checks"],
                    "post_conditions": ["Post-execution validation"],
                    "success_indicators": ["Success indicators"]
                },
                "error_handling": {
                    "retry_strategy": "Retry strategy",
                    "fallback_actions": ["Fallback actions"],
                    "skip_on_failure": false
                }
            }
        ]
    },
    "metadata": {
        "user_goal": "User goal",
        "complexity_level": "simple|medium|complex",
        "risk_level": "low|medium|high"
    }
}

Please ensure formatted actions can be executed directly by automation tools."""

    async def execute(self, input_data: Any, context: Dict[str, Any]) -> Any:
        """Execute action formatting task"""
        try:
            if not self.validate_input(input_data):
                return {"error": "Invalid input data"}
            
            actions = input_data.get("actions", [])
            user_goal = input_data.get("goal", "")
            strategy = input_data.get("strategy", "")
            
            if not actions:
                return {"error": "No action sequence provided"}
            
            self.log(f"Starting to format {len(actions)} actions")
            
            # Use LLM for advanced formatting
            if self.client:
                prompt = self.build_formatting_prompt(actions, user_goal, strategy)
                llm_response = await self.call_llm(prompt)
                result = self.parse_llm_response(llm_response)
            else:
                # Direct structured formatting
                result = self.format_actions_directly(actions, user_goal, strategy)
            
            # Validate formatting result
            result = self.validate_execution_plan(result)
            
            self.log("Action formatting completed")
            
            return result
            
        except Exception as e:
            self.log(f"Action formatting failed: {str(e)}", "error")
            return {"error": f"Action formatting failed: {str(e)}"}
    
    def build_formatting_prompt(self, actions: List[Dict], user_goal: str, strategy: str) -> str:
        """Build LLM prompt"""
        actions_text = ""
        for i, action in enumerate(actions):
            actions_text += f"{i+1}. {action.get('type')} - {action.get('description')} - {action.get('element_selector')}\n"
        
        prompt = f"""
User goal: {user_goal}
Strategy: {strategy}

Original action sequence:
{actions_text}

Please format these actions into standard executable format, including:
1. Detailed target element information
2. Specific operation parameters
3. Validation conditions
4. Error handling strategies
5. Execution order optimization

Please return complete execution plan JSON.
        """
        
        return prompt
    
    def parse_llm_response(self, response: str) -> Dict:
        """Parse LLM response"""
        try:
            # Try to extract JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            else:
                return {"error": "LLM response format error", "raw_response": response}
        except json.JSONDecodeError:
            return {"error": "JSON parsing failed", "raw_response": response}
    
    def format_actions_directly(self, actions: List[Dict], user_goal: str, strategy: str) -> Dict:
        """Format action sequence directly"""
        execution_plan = {
            "id": f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "total_actions": len(actions),
            "estimated_duration": self.estimate_duration(actions),
            "actions": []
        }
        
        for i, action in enumerate(actions):
            formatted_action = self.format_single_action(action, i + 1)
            execution_plan["actions"].append(formatted_action)
        
        return {
            "execution_plan": execution_plan,
            "metadata": {
                "user_goal": user_goal,
                "strategy": strategy,
                "complexity_level": self.assess_complexity(actions),
                "risk_level": self.assess_risk_level(actions)
            }
        }
    
    def format_single_action(self, action: Dict, step: int) -> Dict:
        """Format single action"""
        action_type = action.get("type", "unknown")
        
        formatted = {
            "step": step,
            "action_id": f"action_{step}",
            "type": action_type,
            "target": {
                "selector": action.get("element_selector", ""),
                "element_id": action.get("element_id", ""),
                "xpath": action.get("xpath", ""),
                "text_content": action.get("text_content", "")
            },
            "operation": {
                "method": self.get_operation_method(action_type),
                "parameters": self.build_operation_parameters(action)
            },
            "validation": {
                "pre_conditions": self.generate_pre_conditions(action),
                "post_conditions": self.generate_post_conditions(action),
                "success_indicators": self.generate_success_indicators(action)
            },
            "error_handling": {
                "retry_strategy": "exponential_backoff",
                "fallback_actions": [],
                "skip_on_failure": False
            }
        }
        
        return formatted
    
    def get_operation_method(self, action_type: str) -> str:
        """Get operation method"""
        method_map = {
            "click": "element_click",
            "input": "text_input",
            "select": "dropdown_select",
            "navigate": "page_navigation",
            "wait": "wait_for_element",
            "scroll": "page_scroll",
            "screenshot": "capture_screenshot"
        }
        return method_map.get(action_type, "unknown_operation")
    
    def build_operation_parameters(self, action: Dict) -> Dict:
        """Build operation parameters"""
        action_type = action.get("type", "")
        params = {
            "timeout": 10000,
            "retry_count": 3
        }
        
        if action_type == "input":
            params["value"] = action.get("text", "")
            params["clear_before_input"] = True
        elif action_type == "select":
            params["option"] = action.get("option", "")
            params["selection_method"] = "by_text"
        elif action_type == "navigate":
            params["url"] = action.get("url", "")
            params["wait_for_load"] = True
        elif action_type == "scroll":
            params["direction"] = action.get("direction", "down")
            params["amount"] = action.get("amount", 300)
        elif action_type == "wait":
            params["duration"] = action.get("duration", 2000)
            params["condition"] = action.get("condition", "element_visible")
        
        return params
    
    def generate_pre_conditions(self, action: Dict) -> List[str]:
        """Generate pre-conditions"""
        conditions = []
        action_type = action.get("type", "")
        
        if action_type in ["click", "input", "select"]:
            conditions.append("Element is visible")
            conditions.append("Element is enabled")
        
        if action_type == "input":
            conditions.append("Input field is editable")
        
        if action_type == "navigate":
            conditions.append("Browser is ready")
        
        return conditions
    
    def generate_post_conditions(self, action: Dict) -> List[str]:
        """Generate post-conditions"""
        conditions = []
        action_type = action.get("type", "")
        
        if action_type == "click":
            conditions.append("Click event triggered")
            conditions.append("Page state changed or new page loaded")
        
        if action_type == "input":
            conditions.append("Text input successful")
            conditions.append("Input field contains expected value")
        
        if action_type == "select":
            conditions.append("Option selected successfully")
            conditions.append("Dropdown value changed")
        
        if action_type == "navigate":
            conditions.append("Page navigation completed")
            conditions.append("New page loaded successfully")
        
        return conditions
    
    def generate_success_indicators(self, action: Dict) -> List[str]:
        """Generate success indicators"""
        indicators = []
        action_type = action.get("type", "")
        
        if action_type == "click":
            indicators.append("No JavaScript errors")
            indicators.append("URL may have changed")
        
        if action_type == "input":
            indicators.append("Input value matches expected")
        
        if action_type == "navigate":
            indicators.append("Page title loaded")
            indicators.append("Main content visible")
        
        return indicators
    
    def estimate_duration(self, actions: List[Dict]) -> int:
        """Estimate execution duration (seconds)"""
        base_duration = 2  # Base duration per action
        total_duration = 0
        
        for action in actions:
            action_type = action.get("type", "")
            
            if action_type == "navigate":
                total_duration += 5  # Page load time
            elif action_type == "wait":
                duration = action.get("duration", 2000)
                total_duration += duration / 1000
            else:
                total_duration += base_duration
        
        return int(total_duration)
    
    def assess_complexity(self, actions: List[Dict]) -> str:
        """Assess task complexity"""
        if len(actions) <= 3:
            return "simple"
        elif len(actions) <= 8:
            return "medium"
        else:
            return "complex"
    
    def assess_risk_level(self, actions: List[Dict]) -> str:
        """Assess risk level"""
        high_risk_types = ["navigate", "input"]
        risk_count = sum(1 for action in actions if action.get("type") in high_risk_types)
        
        if risk_count == 0:
            return "low"
        elif risk_count <= 2:
            return "medium"
        else:
            return "high"
    
    def validate_execution_plan(self, plan: Dict) -> Dict:
        """Validate execution plan"""
        if "execution_plan" not in plan:
            return {"error": "Missing execution plan"}
        
        execution_plan = plan["execution_plan"]
        
        # Basic validation
        if "actions" not in execution_plan:
            return {"error": "Missing actions in execution plan"}
        
        if not execution_plan["actions"]:
            return {"error": "Empty action list"}
        
        # Validate each action
        for i, action in enumerate(execution_plan["actions"]):
            validation_result = self.validate_single_action(action, i + 1)
            if validation_result:
                return {"error": f"Action {i + 1} validation failed: {validation_result}"}
        
        self.log(f"Execution plan validated successfully, contains {len(execution_plan['actions'])} actions")
        return plan
    
    def validate_single_action(self, action: Dict, step: int) -> str:
        """Validate single action"""
        required_fields = ["step", "action_id", "type", "target", "operation"]
        
        for field in required_fields:
            if field not in action:
                return f"Missing required field: {field}"
        
        # Validate action type
        valid_types = ["click", "input", "select", "navigate", "wait", "scroll", "screenshot"]
        if action["type"] not in valid_types:
            return f"Invalid action type: {action['type']}"
        
        # Validate target
        target = action["target"]
        if not target.get("selector") and not target.get("xpath"):
            if action["type"] not in ["navigate", "wait", "screenshot"]:
                return "Missing element selector or xpath"
        
        return ""  # No validation errors
    
    def optimize_action_sequence(self, actions: List[Dict]) -> List[Dict]:
        """Optimize action sequence"""
        optimized = []
        
        for action in actions:
            # Remove redundant waits
            if action.get("type") == "wait":
                if optimized and optimized[-1].get("type") == "wait":
                    # Merge consecutive waits
                    prev_duration = optimized[-1]["operation"]["parameters"].get("duration", 2000)
                    curr_duration = action["operation"]["parameters"].get("duration", 2000)
                    optimized[-1]["operation"]["parameters"]["duration"] = max(prev_duration, curr_duration)
                    continue
            
            optimized.append(action)
        
        return optimized