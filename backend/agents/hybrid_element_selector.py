from typing import Any, Dict, List
import asyncio
from .element_selector import ElementSelectorAgent
from .vision_agent import VisionAgent

class HybridElementSelector(ElementSelectorAgent):
    """Hybrid Element Selector - Combines traditional DOM parsing and computer vision"""
    
    def __init__(self, agent_id: str, config):
        super().__init__(agent_id, config)
        self.vision_agent = VisionAgent(f"{agent_id}_vision", config)
    
    def get_system_prompt(self) -> str:
        return """You are an advanced hybrid element selector agent.

You combine two element detection methods:
1. Traditional DOM/HTML parsing
2. Computer vision analysis

Your tasks are:
1. Use DOM parsing to extract structured element information
2. Use computer vision to validate and supplement element detection
3. Merge results from both methods to provide the most accurate element list
4. Provide multiple positioning methods for each element (CSS selector + visual coordinates)

Advantages of hybrid detection:
- Higher detection accuracy
- Adaptability to dynamic content
- Handle Canvas and complex UI components
- Provide fallback positioning methods

Output format:
{
    "elements": [
        {
            "id": "element_1",
            "detection_method": "hybrid|dom_only|vision_only",
            "dom_info": {
                "tag": "button",
                "selector": "#submit-btn",
                "text": "Submit",
                "attributes": {...}
            },
            "vision_info": {
                "bounding_box": {"x": 100, "y": 200, "width": 80, "height": 30},
                "center_point": {"x": 140, "y": 215},
                "confidence": 0.95,
                "visual_description": "Blue button"
            },
            "confidence": 0.98,
            "interaction_type": "click",
            "positioning_options": ["css_selector", "xpath", "visual_coordinates"],
            "relevance_score": 0.9
        }
    ],
    "detection_summary": {
        "dom_elements_found": 15,
        "vision_elements_found": 8,
        "matched_elements": 12,
        "hybrid_accuracy": 0.92
    }
}

Please ensure accurate and reliable element positioning information is provided."""

    async def execute(self, input_data: Any, context: Dict[str, Any]) -> Any:
        """Execute hybrid element selection"""
        try:
            self.log("Starting hybrid element detection...")
            
            # 1. Execute traditional DOM parsing
            dom_result = await super().execute(input_data, context)
            dom_elements = dom_result.get("elements", [])
            
            # 2. Get page screenshot and perform visual analysis
            screenshot_path = await self.get_page_screenshot(context)
            if screenshot_path:
                vision_input = {
                    "screenshot_path": screenshot_path,
                    "goal": input_data.get("goal", "")
                }
                vision_result = await self.vision_agent.execute(vision_input, context)
                vision_elements = vision_result.get("visual_elements", [])
            else:
                vision_elements = []
                self.log("Unable to get page screenshot, using DOM parsing only", "warning")
            
            # 3. Merge DOM and visual detection results
            hybrid_elements = self.merge_detection_results(dom_elements, vision_elements)
            
            # 4. Use LLM to optimize final results
            if self.client:
                optimized_result = await self.optimize_with_llm(
                    hybrid_elements, input_data.get("goal", "")
                )
            else:
                optimized_result = hybrid_elements
            
            # Generate detection summary
            detection_summary = {
                "dom_elements_found": len(dom_elements),
                "vision_elements_found": len(vision_elements),
                "matched_elements": len([e for e in hybrid_elements if e.get("detection_method") == "hybrid"]),
                "hybrid_accuracy": self.calculate_hybrid_accuracy(hybrid_elements)
            }
            
            self.log(f"Hybrid detection completed: DOM({len(dom_elements)}) + Vision({len(vision_elements)}) = Merged({len(hybrid_elements)})")
            
            return {
                "elements": optimized_result,
                "detection_summary": detection_summary,
                "method": "hybrid_detection"
            }
            
        except Exception as e:
            self.log(f"Hybrid element selection failed: {str(e)}", "error")
            # Fallback to traditional method
            return await super().execute(input_data, context)
    
    async def get_page_screenshot(self, context: Dict[str, Any]) -> str:
        """Get page screenshot"""
        try:
            # Get browser controller from context
            browser_controller = context.get("browser_controller")
            if browser_controller:
                screenshot_path = await browser_controller.take_screenshot()
                return screenshot_path
            else:
                self.log("Browser controller not found", "warning")
                return None
        except Exception as e:
            self.log(f"Screenshot failed: {str(e)}", "error")
            return None
    
    def merge_detection_results(self, dom_elements: List[Dict], vision_elements: List[Dict]) -> List[Dict]:
        """Merge DOM and visual detection results"""
        hybrid_elements = []
        matched_vision_indices = set()
        
        # 1. Try to match DOM and visual elements
        for dom_elem in dom_elements:
            best_match = None
            best_match_score = 0
            best_match_index = -1
            
            for i, vision_elem in enumerate(vision_elements):
                if i in matched_vision_indices:
                    continue
                
                match_score = self.calculate_match_score(dom_elem, vision_elem)
                if match_score > best_match_score and match_score > 0.5:  # Adjustable threshold
                    best_match = vision_elem
                    best_match_score = match_score
                    best_match_index = i
            
            if best_match:
                matched_vision_indices.add(best_match_index)
                # Create hybrid element
                hybrid_elem = self.create_hybrid_element(dom_elem, best_match, best_match_score)
                hybrid_elements.append(hybrid_elem)
            else:
                # Pure DOM element
                pure_dom_elem = self.create_pure_dom_element(dom_elem)
                hybrid_elements.append(pure_dom_elem)
        
        # 2. Add unmatched visual elements
        for i, vision_elem in enumerate(vision_elements):
            if i not in matched_vision_indices:
                pure_vision_elem = self.create_pure_vision_element(vision_elem)
                hybrid_elements.append(pure_vision_elem)
        
        # 3. Sort by confidence
        hybrid_elements.sort(key=lambda x: x.get("confidence", 0), reverse=True)
        
        return hybrid_elements
    
    def calculate_match_score(self, dom_elem: Dict, vision_elem: Dict) -> float:
        """Calculate match score between DOM element and visual element"""
        score = 0.0
        
        # Text content matching
        dom_text = dom_elem.get("text", "").lower().strip()
        vision_text = vision_elem.get("text_content", "").lower().strip()
        
        if dom_text and vision_text:
            # Simple text similarity
            if dom_text in vision_text or vision_text in dom_text:
                score += 0.4
            elif any(word in vision_text for word in dom_text.split() if len(word) > 2):
                score += 0.2
        
        # Element type matching
        dom_type = self.infer_type_from_dom(dom_elem)
        vision_type = vision_elem.get("type", "")
        
        if dom_type == vision_type:
            score += 0.3
        elif self.are_types_compatible(dom_type, vision_type):
            score += 0.15
        
        # Position reasonableness (if coordinate information is available)
        # This needs to be extended to include DOM element coordinates
        # Can be obtained through JavaScript's getBoundingClientRect()
        
        return min(score, 1.0)
    
    def infer_type_from_dom(self, dom_elem: Dict) -> str:
        """Infer type from DOM element"""
        tag = dom_elem.get("tag", "").lower()
        
        if tag == "button":
            return "button"
        elif tag == "a":
            return "link"
        elif tag in ["input", "textarea"]:
            return "input"
        elif tag in ["select"]:
            return "select"
        elif tag in ["img"]:
            return "image"
        else:
            return "text"
    
    def are_types_compatible(self, type1: str, type2: str) -> bool:
        """Check if types are compatible"""
        compatible_pairs = [
            ("button", "text"),  # Buttons might be recognized as text
            ("input", "text"),   # Input fields might be recognized as text
            ("link", "text"),    # Links might be recognized as text
        ]
        
        return (type1, type2) in compatible_pairs or (type2, type1) in compatible_pairs
    
    def create_hybrid_element(self, dom_elem: Dict, vision_elem: Dict, match_score: float) -> Dict:
        """Create hybrid element"""
        return {
            "id": f"hybrid_{dom_elem.get('id', 'unknown')}",
            "detection_method": "hybrid",
            "dom_info": {
                "tag": dom_elem.get("tag"),
                "selector": dom_elem.get("selector"),
                "text": dom_elem.get("text"),
                "attributes": dom_elem.get("attributes", {})
            },
            "vision_info": {
                "bounding_box": vision_elem.get("bounding_box"),
                "center_point": vision_elem.get("center_point"),
                "confidence": vision_elem.get("confidence", 0),
                "visual_description": vision_elem.get("visual_description")
            },
            "confidence": min(dom_elem.get("relevance_score", 0.5) + vision_elem.get("confidence", 0.5), 1.0),
            "match_score": match_score,
            "interaction_type": dom_elem.get("interaction_type", "click"),
            "positioning_options": ["css_selector", "xpath", "visual_coordinates"],
            "relevance_score": max(dom_elem.get("relevance_score", 0), vision_elem.get("interaction_probability", 0))
        }
    
    def create_pure_dom_element(self, dom_elem: Dict) -> Dict:
        """Create pure DOM element"""
        return {
            "id": f"dom_{dom_elem.get('id', 'unknown')}",
            "detection_method": "dom_only",
            "dom_info": {
                "tag": dom_elem.get("tag"),
                "selector": dom_elem.get("selector"),
                "text": dom_elem.get("text"),
                "attributes": dom_elem.get("attributes", {})
            },
            "vision_info": None,
            "confidence": dom_elem.get("relevance_score", 0.5),
            "interaction_type": dom_elem.get("interaction_type", "click"),
            "positioning_options": ["css_selector", "xpath"],
            "relevance_score": dom_elem.get("relevance_score", 0.5)
        }
    
    def create_pure_vision_element(self, vision_elem: Dict) -> Dict:
        """Create pure visual element"""
        return {
            "id": f"vision_{vision_elem.get('id', 'unknown')}",
            "detection_method": "vision_only",
            "dom_info": None,
            "vision_info": {
                "bounding_box": vision_elem.get("bounding_box"),
                "center_point": vision_elem.get("center_point"),
                "confidence": vision_elem.get("confidence", 0),
                "visual_description": vision_elem.get("visual_description")
            },
            "confidence": vision_elem.get("confidence", 0.5),
            "interaction_type": vision_elem.get("type", "click"),
            "positioning_options": ["visual_coordinates"],
            "relevance_score": vision_elem.get("interaction_probability", 0.5)
        }
    
    def calculate_hybrid_accuracy(self, hybrid_elements: List[Dict]) -> float:
        """Calculate hybrid detection accuracy"""
        if not hybrid_elements:
            return 0.0
        
        total_confidence = sum(elem.get("confidence", 0) for elem in hybrid_elements)
        average_confidence = total_confidence / len(hybrid_elements)
        
        # Hybrid elements usually have higher accuracy
        hybrid_count = len([e for e in hybrid_elements if e.get("detection_method") == "hybrid"])
        hybrid_bonus = (hybrid_count / len(hybrid_elements)) * 0.1
        
        return min(average_confidence + hybrid_bonus, 1.0)
    
    async def optimize_with_llm(self, elements: List[Dict], user_goal: str) -> List[Dict]:
        """Use LLM to optimize merge results"""
        if not elements:
            return elements
        
        # Build element summary
        elements_summary = ""
        for elem in elements[:10]:  # Limit quantity
            elements_summary += f"- {elem['detection_method']}: {elem.get('dom_info', {}).get('text', 'N/A')} (confidence: {elem['confidence']:.2f})\n"
        
        prompt = f"""
User goal: {user_goal}

Hybrid detected elements:
{elements_summary}

Please analyze the relevance of these elements to the user goal and:
1. Re-evaluate relevance scores
2. Recommend best positioning methods
3. Identify the top 5 most important elements
4. Provide operation suggestions

Please maintain the original element structure, only optimize scores and sorting.
        """
        
        try:
            llm_response = await self.call_llm(prompt)
            
            # Here we could parse LLM response to adjust element scores
            # Simplified processing: adjust relevance based on user goal
            goal_keywords = user_goal.lower().split()
            for elem in elements:
                text = elem.get("dom_info", {}).get("text", "").lower()
                if any(keyword in text for keyword in goal_keywords):
                    elem["relevance_score"] = min(elem["relevance_score"] + 0.2, 1.0)
            
            # Re-sort
            elements.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
            
            return elements[:15]  # Return top 15 most relevant elements
            
        except Exception as e:
            self.log(f"LLM optimization failed: {str(e)}", "warning")
            return elements