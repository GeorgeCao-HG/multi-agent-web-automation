import json
import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup

from .base_agent import BaseAgent

class ElementSelectorAgent(BaseAgent):
    """Element Selector Agent - Extract relevant interactive elements from web pages"""
    
    def get_system_prompt(self) -> str:
        return """You are a professional web element selector agent.

Your tasks are:
1. Analyze the provided HTML content
2. Extract TOP 10 most relevant interactive elements based on user goals
3. Only select truly interactive elements (buttons, links, input fields, etc.)
4. Return standardized JSON format

Interactive elements include:
- <a> links
- <button> buttons
- <input> input fields
- <select> dropdown boxes
- <textarea> text areas
- Elements with onclick events

Output format:
{
    "elements": [
        {
            "id": "Element ID or generated unique identifier",
            "tag": "Tag name",
            "text": "Element text content",
            "attributes": {
                "href": "Link address",
                "class": "CSS class names",
                "onclick": "Click event"
            },
            "selector": "CSS selector",
            "relevance_score": 0.9,
            "interaction_type": "click|input|select"
        }
    ]
}

Please ensure selected elements are highly relevant to user goals and sorted by relevance score in descending order."""

    async def execute(self, input_data: Any, context: Dict[str, Any]) -> Any:
        """Execute element selection task"""
        try:
            if not self.validate_input(input_data):
                return {"error": "Invalid input data"}
            
            html_content = input_data.get("html", "")
            user_goal = input_data.get("goal", "")
            
            if not html_content:
                return {"error": "No HTML content provided"}
            
            self.log(f"Starting HTML analysis, user goal: {user_goal}")
            
            # Preprocess HTML, extract interactive elements
            interactive_elements = self.extract_interactive_elements(html_content)
            
            if not interactive_elements:
                return {"elements": [], "message": "No interactive elements found"}
            
            # Use LLM to analyze element relevance
            prompt = self.build_selection_prompt(interactive_elements, user_goal)
            
            if self.client:
                llm_response = await self.call_llm(prompt)
                result = self.parse_llm_response(llm_response)
            else:
                # Simulation mode: use simple keyword matching
                result = self.simulate_element_selection(interactive_elements, user_goal)
            
            self.log(f"Selected {len(result.get('elements', []))} relevant elements")
            
            return result
            
        except Exception as e:
            self.log(f"Element selection failed: {str(e)}", "error")
            return {"error": f"Element selection failed: {str(e)}"}
    
    def extract_interactive_elements(self, html_content: str) -> List[Dict]:
        """Extract interactive elements from HTML"""
        soup = BeautifulSoup(html_content, 'html.parser')
        elements = []
        
        # Define selectors for interactive elements
        interactive_selectors = [
            'a[href]',  # links
            'button',   # buttons
            'input',    # input fields
            'select',   # dropdown boxes
            'textarea', # text areas
            '[onclick]', # elements with click events
            '[role="button"]', # ARIA按钮
            '[tabindex]' # 可聚焦元素
        ]
        
        for selector in interactive_selectors:
            found_elements = soup.select(selector)
            
            for i, elem in enumerate(found_elements):
                element_id = elem.get('id') or f"{elem.name}_{i}"
                
                element_info = {
                    "id": element_id,
                    "tag": elem.name,
                    "text": elem.get_text(strip=True)[:100],  # 限制文本长度
                    "attributes": {},
                    "selector": self.generate_css_selector(elem),
                    "interaction_type": self.determine_interaction_type(elem)
                }
                
                # 提取重要属性
                important_attrs = ['href', 'class', 'id', 'name', 'type', 'placeholder', 'value', 'onclick']
                for attr in important_attrs:
                    if elem.get(attr):
                        element_info["attributes"][attr] = elem.get(attr)
                
                elements.append(element_info)
        
        # 去重（基于selector）
        unique_elements = []
        seen_selectors = set()
        
        for elem in elements:
            if elem["selector"] not in seen_selectors:
                unique_elements.append(elem)
                seen_selectors.add(elem["selector"])
        
        return unique_elements[:50]  # 限制元素数量
    
    def generate_css_selector(self, element) -> str:
        """生成CSS选择器"""
        if element.get('id'):
            return f"#{element['id']}"
        
        selector_parts = [element.name]
        
        if element.get('class'):
            classes = element['class']
            if isinstance(classes, list):
                classes = classes[0]  # 只用第一个class
            selector_parts.append(f".{classes}")
        
        return "".join(selector_parts)
    
    def determine_interaction_type(self, element) -> str:
        """确定交互类型"""
        tag = element.name.lower()
        element_type = element.get('type', '').lower()
        
        if tag == 'a':
            return 'click'
        elif tag == 'button':
            return 'click'
        elif tag == 'input':
            if element_type in ['text', 'email', 'password', 'search']:
                return 'input'
            elif element_type in ['submit', 'button']:
                return 'click'
            else:
                return 'input'
        elif tag == 'select':
            return 'select'
        elif tag == 'textarea':
            return 'input'
        elif element.get('onclick'):
            return 'click'
        else:
            return 'click'
    
    def build_selection_prompt(self, elements: List[Dict], user_goal: str) -> str:
        """构建LLM提示词"""
        elements_text = ""
        for i, elem in enumerate(elements[:20]):  # 限制发送给LLM的元素数量
            elements_text += f"{i+1}. {elem['tag']} - '{elem['text'][:50]}' - {elem.get('attributes', {})}\n"
        
        prompt = f"""
用户目标: {user_goal}

以下是网页中找到的可交互元素：
{elements_text}

请从这些元素中选择TOP 10最相关的元素，考虑：
1. 与用户目标的相关性
2. 元素的可用性和重要性
3. 完成目标所需的操作步骤

请返回JSON格式的结果，包含选中的元素及其相关性评分（0-1）。
        """
        
        return prompt
    
    def parse_llm_response(self, response: str) -> Dict:
        """解析LLM响应"""
        try:
            # 尝试提取JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            else:
                return {"error": "LLM响应格式错误", "raw_response": response}
        except json.JSONDecodeError:
            return {"error": "JSON解析失败", "raw_response": response}
    
    def simulate_element_selection(self, elements: List[Dict], user_goal: str) -> Dict:
        """模拟元素选择（当LLM不可用时）"""
        goal_keywords = user_goal.lower().split()
        
        scored_elements = []
        
        for elem in elements:
            score = 0
            text = elem['text'].lower()
            
            # 简单的关键词匹配评分
            for keyword in goal_keywords:
                if keyword in text:
                    score += 0.3
            
            # 根据元素类型调整评分
            if elem['interaction_type'] == 'click':
                score += 0.2
            elif elem['interaction_type'] == 'input':
                score += 0.1
            
            elem['relevance_score'] = min(score, 1.0)
            scored_elements.append(elem)
        
        # 按评分排序并取前10个
        scored_elements.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return {
            "elements": scored_elements[:10],
            "message": "使用模拟模式选择元素"
        }