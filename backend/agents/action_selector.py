import json
import re
from typing import Any, Dict, List

from .base_agent import BaseAgent

class ActionSelectorAgent(BaseAgent):
    """Action Selector Agent - Determine the most appropriate operations based on selected elements"""
    
    def get_system_prompt(self) -> str:
        return """You are a professional action selector agent.

Your tasks are:
1. Analyze user goals and available elements
2. Determine the optimal operation sequence needed to complete goals
3. Specify specific elements and parameters for each operation
4. Return standardized action sequences

Supported action types:
- click: Click element
- input: Input text in input field
- select: Select option in dropdown
- navigate: Navigate to new page
- wait: Wait for page load or element appearance
- scroll: Scroll page
- screenshot: Take screenshot

Output format:
{
    "actions": [
        {
            "id": "action_1",
            "type": "click|input|select|navigate|wait|scroll|screenshot",
            "element_selector": "CSS selector",
            "element_id": "Element ID",
            "parameters": {
                "text": "Text to input",
                "option": "Option to select",
                "url": "Navigation URL",
                "timeout": 5000,
                "scroll_direction": "down|up",
                "scroll_amount": 300
            },
            "description": "Action description",
            "priority": 1,
            "condition": "Execution condition (optional)"
        }
    ],
    "strategy": "Overall strategy description",
    "estimated_steps": 3
}

Please ensure the action sequence is logically sound and can effectively achieve the user goal."""

    async def execute(self, input_data: Any, context: Dict[str, Any]) -> Any:
        """Execute action selection task"""
        try:
            if not self.validate_input(input_data):
                return {"error": "Invalid input data"}
            
            elements = input_data.get("elements", [])
            user_goal = input_data.get("goal", "")
            current_url = input_data.get("url", "")
            
            if not elements:
                return {"error": "No available elements provided"}
            
            self.log(f"Starting action selection, goal: {user_goal}, available elements: {len(elements)}")
            
            # Use LLM to analyze and select actions
            prompt = self.build_action_prompt(elements, user_goal, current_url)
            
            if self.client:
                llm_response = await self.call_llm(prompt)
                result = self.parse_llm_response(llm_response)
            else:
                # Simulation mode: rule-based action selection
                result = self.simulate_action_selection(elements, user_goal)
            
            # Validate and optimize action sequence
            result = self.validate_actions(result)
            
            self.log(f"Selected {len(result.get('actions', []))} actions")
            
            return result
            
        except Exception as e:
            self.log(f"Action selection failed: {str(e)}", "error")
            return {"error": f"Action selection failed: {str(e)}"}
    
    def build_action_prompt(self, elements: List[Dict], user_goal: str, current_url: str) -> str:
        """Build LLM prompt"""
        elements_text = ""
        for i, elem in enumerate(elements):
            elements_text += f"{i+1}. ID: {elem.get('id')} | Tag: {elem.get('tag')} | Text: '{elem.get('text', '')[:50]}' | Type: {elem.get('interaction_type')} | Selector: {elem.get('selector')}\n"
        
        prompt = f"""
Current page: {current_url}
User goal: {user_goal}

Available page elements:
{elements_text}

Please analyze the user goal and design a reasonable action sequence to achieve this goal. Consider:
1. Logical order of actions
2. Necessary parameters for each action
3. Possible waiting times needed
4. Error handling and fallback options

Please return the action sequence in JSON format.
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
    
    def simulate_action_selection(self, elements: List[Dict], user_goal: str) -> Dict:
        """Simulate action selection (when LLM is unavailable)"""
        actions = []
        goal_lower = user_goal.lower()
        
        # Rules based on common patterns
        patterns = self.analyze_goal_patterns(goal_lower)
        
        for i, elem in enumerate(elements[:5]):  # Limit number of elements processed
            action = self.create_action_for_element(elem, patterns, i + 1)
            if action:
                actions.append(action)
        
        return {
            "actions": actions,
            "strategy": f"Pattern-based action selection: {', '.join(patterns)}",
            "estimated_steps": len(actions)
        }
    
    def analyze_goal_patterns(self, goal: str) -> List[str]:
        """Analyze patterns in the goal"""
        patterns = []
        
        # Navigation pattern
        if any(word in goal for word in ['open', 'visit', 'enter', 'navigate', 'go to']):
            patterns.append('navigation')
        
        # Search pattern
        if any(word in goal for word in ['search', 'find']):
            patterns.append('search')
        
        # Login pattern
        if any(word in goal for word in ['login', 'sign in']):
            patterns.append('login')
        
        # Form filling pattern
        if any(word in goal for word in ['form', 'submit', 'fill']):
            patterns.append('form_filling')
        
        # 购买模式
        if any(word in goal for word in ['购买', '下单', 'buy', 'purchase', 'order']):
            patterns.append('purchase')
        
        # 点击模式
        if any(word in goal for word in ['点击', '按', 'click']):
            patterns.append('click')
        
        return patterns or ['general_interaction']
    
    def create_action_for_element(self, element: Dict, patterns: List[str], priority: int) -> Dict:
        """为元素创建动作"""
        interaction_type = element.get('interaction_type', 'click')
        text = element.get('text', '').lower()
        
        action = {
            "id": f"action_{priority}",
            "type": interaction_type,
            "element_selector": element.get('selector'),
            "element_id": element.get('id'),
            "parameters": {},
            "description": f"与元素 '{element.get('text', '')[:30]}' 交互",
            "priority": priority
        }
        
        # 根据交互类型设置参数
        if interaction_type == 'input':
            if 'search' in patterns and any(word in text for word in ['搜索', 'search']):
                action['parameters']['text'] = "搜索关键词"
            elif 'login' in patterns:
                if any(word in text for word in ['用户名', 'username', 'email']):
                    action['parameters']['text'] = "用户名或邮箱"
                elif any(word in text for word in ['密码', 'password']):
                    action['parameters']['text'] = "密码"
            else:
                action['parameters']['text'] = "输入内容"
        
        elif interaction_type == 'click':
            if 'login' in patterns and any(word in text for word in ['登录', 'login', '提交']):
                action['description'] = "点击登录按钮"
            elif 'search' in patterns and any(word in text for word in ['搜索', 'search']):
                action['description'] = "点击搜索按钮"
        
        elif interaction_type == 'select':
            action['parameters']['option'] = "选择合适的选项"
        
        return action
    
    def validate_actions(self, actions_result: Dict) -> Dict:
        """验证和优化动作序列"""
        if "actions" not in actions_result:
            return actions_result
        
        actions = actions_result["actions"]
        validated_actions = []
        
        for action in actions:
            # 确保必需字段存在
            if not action.get('type') or not action.get('element_selector'):
                continue
            
            # 设置默认值
            action.setdefault('id', f"action_{len(validated_actions) + 1}")
            action.setdefault('parameters', {})
            action.setdefault('priority', len(validated_actions) + 1)
            
            # 添加等待动作（在需要时）
            if action['type'] in ['click', 'submit'] and len(validated_actions) > 0:
                wait_action = {
                    "id": f"wait_after_{action['id']}",
                    "type": "wait",
                    "parameters": {"timeout": 2000},
                    "description": "等待页面响应",
                    "priority": action['priority'] + 0.5
                }
                validated_actions.append(wait_action)
            
            validated_actions.append(action)
        
        actions_result["actions"] = validated_actions
        actions_result["estimated_steps"] = len(validated_actions)
        
        return actions_result