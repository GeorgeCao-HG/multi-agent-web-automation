import cv2
import numpy as np
from typing import Any, Dict, List, Tuple
import base64
from PIL import Image
import io
import requests

from .base_agent import BaseAgent

class VisionAgent(BaseAgent):
    """Computer Vision Agent - Visual element detection and analysis"""
    
    def get_system_prompt(self) -> str:
        return """You are a professional computer vision agent.

Your tasks are:
1. Analyze web page screenshots
2. Identify interactive UI elements
3. Provide visual coordinates and descriptions of elements
4. Combine with traditional DOM selectors to provide more accurate element positioning

Supported visual analysis:
- Button recognition
- Input field detection
- Link identification
- Image analysis
- Text area detection
- Layout analysis

Output format:
{
    "visual_elements": [
        {
            "id": "visual_element_1",
            "type": "button|input|link|image|text",
            "bounding_box": {
                "x": 100, "y": 200, "width": 80, "height": 30
            },
            "center_point": {"x": 140, "y": 215},
            "confidence": 0.95,
            "text_content": "Recognized text",
            "visual_description": "Blue button with rounded border",
            "interaction_probability": 0.9
        }
    ],
    "page_layout": {
        "header": {"x": 0, "y": 0, "width": 1920, "height": 80},
        "main_content": {"x": 0, "y": 80, "width": 1920, "height": 800},
        "footer": {"x": 0, "y": 880, "width": 1920, "height": 120}
    }
}

Please provide accurate coordinate information for element positioning."""

    async def execute(self, input_data: Any, context: Dict[str, Any]) -> Any:
        """Execute visual analysis task"""
        try:
            screenshot_path = input_data.get("screenshot_path", "")
            screenshot_base64 = input_data.get("screenshot_base64", "")
            user_goal = input_data.get("goal", "")
            
            if not screenshot_path and not screenshot_base64:
                return {"error": "No screenshot data provided"}
            
            self.log("Starting visual analysis...")
            
            # Load image
            if screenshot_path:
                image = cv2.imread(screenshot_path)
            else:
                image = self.decode_base64_image(screenshot_base64)
            
            if image is None:
                return {"error": "Unable to load image"}
            
            # Execute visual analysis
            visual_elements = await self.analyze_visual_elements(image, user_goal)
            page_layout = self.analyze_page_layout(image)
            
            # Use LLM to enhance analysis results
            if self.client:
                enhanced_result = await self.enhance_with_llm(
                    visual_elements, page_layout, user_goal, screenshot_base64 or self.image_to_base64(image)
                )
            else:
                enhanced_result = {
                    "visual_elements": visual_elements,
                    "page_layout": page_layout
                }
            
            self.log(f"Identified {len(visual_elements)} visual elements")
            
            return enhanced_result
            
        except Exception as e:
            self.log(f"Visual analysis failed: {str(e)}", "error")
            return {"error": f"Visual analysis failed: {str(e)}"}
    
    def decode_base64_image(self, base64_string: str) -> np.ndarray:
        """Decode base64 image"""
        try:
            image_data = base64.b64decode(base64_string)
            image = Image.open(io.BytesIO(image_data))
            return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        except Exception as e:
            self.log(f"Image decoding failed: {str(e)}", "error")
            return None
    
    def image_to_base64(self, image: np.ndarray) -> str:
        """Convert image to base64"""
        try:
            _, buffer = cv2.imencode('.png', image)
            return base64.b64encode(buffer).decode('utf-8')
        except Exception as e:
            self.log(f"Image encoding failed: {str(e)}", "error")
            return ""
    
    async def analyze_visual_elements(self, image: np.ndarray, user_goal: str) -> List[Dict]:
        """Analyze visual elements"""
        elements = []
        
        # Button detection
        buttons = self.detect_buttons(image)
        elements.extend(buttons)
        
        # Input field detection
        inputs = self.detect_input_fields(image)
        elements.extend(inputs)
        
        # Text detection
        texts = self.detect_text_regions(image)
        elements.extend(texts)
        
        # Image detection
        images = self.detect_images(image)
        elements.extend(images)
        
        return elements
    
    def detect_buttons(self, image: np.ndarray) -> List[Dict]:
        """Detect button elements"""
        buttons = []
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Use edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for i, contour in enumerate(contours):
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            
            # Filter regions that are too small or too large
            if w < 20 or h < 10 or w > 300 or h > 100:
                continue
            
            # Calculate aspect ratio
            aspect_ratio = w / h
            
            # Buttons are usually rectangular with reasonable aspect ratio
            if 1.5 <= aspect_ratio <= 8:
                buttons.append({
                    "id": f"button_{i}",
                    "type": "button",
                    "bounding_box": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                    "center_point": {"x": int(x + w/2), "y": int(y + h/2)},
                    "confidence": 0.7,
                    "visual_description": f"Rectangular area, width {w}px, height {h}px",
                    "interaction_probability": 0.8
                })
        
        return buttons
    
    def detect_input_fields(self, image: np.ndarray) -> List[Dict]:
        """Detect input fields"""
        inputs = []
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect rectangular borders (input fields usually have borders)
        edges = cv2.Canny(gray, 30, 100)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for i, contour in enumerate(contours):
            x, y, w, h = cv2.boundingRect(contour)
            
            # Input fields are usually long rectangles
            if w < 50 or h < 15 or h > 50:
                continue
            
            aspect_ratio = w / h
            if aspect_ratio > 3:  # Input field width is usually greater than height
                inputs.append({
                    "id": f"input_{i}",
                    "type": "input",
                    "bounding_box": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                    "center_point": {"x": int(x + w/2), "y": int(y + h/2)},
                    "confidence": 0.6,
                    "visual_description": f"Input field, width {w}px, height {h}px",
                    "interaction_probability": 0.9
                })
        
        return inputs
    
    def detect_text_regions(self, image: np.ndarray) -> List[Dict]:
        """Detect text regions"""
        texts = []
        
        try:
            # OCR libraries like pytesseract can be integrated here
            # import pytesseract
            # text_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Simplified version: contour-based text region detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Text usually has specific texture features
            # Use morphological operations to detect text regions
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
            morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
            
            # Find text contours
            contours, _ = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for i, contour in enumerate(contours[:10]):  # Limit quantity
                x, y, w, h = cv2.boundingRect(contour)
                
                if w < 30 or h < 10 or w > 500 or h > 50:
                    continue
                
                texts.append({
                    "id": f"text_{i}",
                    "type": "text",
                    "bounding_box": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                    "center_point": {"x": int(x + w/2), "y": int(y + h/2)},
                    "confidence": 0.5,
                    "text_content": "Text content",  # OCR can be used for extraction here
                    "visual_description": f"Text area, width {w}px, height {h}px",
                    "interaction_probability": 0.3
                })
            
        except Exception as e:
            self.log(f"Text detection failed: {str(e)}", "warning")
        
        return texts
    
    def detect_images(self, image: np.ndarray) -> List[Dict]:
        """Detect image elements"""
        images = []
        
        # Simplified version: detect larger rectangular areas as images
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for i, contour in enumerate(contours):
            x, y, w, h = cv2.boundingRect(contour)
            
            # Images are usually larger rectangles
            if w < 100 or h < 100 or w > 800 or h > 600:
                continue
            
            aspect_ratio = w / h
            if 0.5 <= aspect_ratio <= 3:  # Reasonable aspect ratio
                images.append({
                    "id": f"image_{i}",
                    "type": "image",
                    "bounding_box": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                    "center_point": {"x": int(x + w/2), "y": int(y + h/2)},
                    "confidence": 0.6,
                    "visual_description": f"Image area, width {w}px, height {h}px",
                    "interaction_probability": 0.4
                })
        
        return images
    
    def analyze_page_layout(self, image: np.ndarray) -> Dict:
        """Analyze page layout"""
        h, w = image.shape[:2]
        
        # Simplified layout analysis
        layout = {
            "header": {"x": 0, "y": 0, "width": w, "height": int(h * 0.1)},
            "main_content": {"x": 0, "y": int(h * 0.1), "width": w, "height": int(h * 0.8)},
            "footer": {"x": 0, "y": int(h * 0.9), "width": w, "height": int(h * 0.1)}
        }
        
        return layout
    
    async def enhance_with_llm(self, visual_elements: List[Dict], page_layout: Dict, 
                              user_goal: str, screenshot_base64: str) -> Dict:
        """Use LLM to enhance visual analysis results"""
        
        # Build prompt containing visual information
        elements_summary = "\n".join([
            f"- {elem['type']} at ({elem['center_point']['x']}, {elem['center_point']['y']}) "
            f"size: {elem['bounding_box']['width']}x{elem['bounding_box']['height']}"
            for elem in visual_elements
        ])
        
        prompt = f"""
Visual analysis results based on screenshot:

User goal: {user_goal}

Detected visual elements:
{elements_summary}

Page layout:
- Header: {page_layout['header']}
- Main: {page_layout['main_content']}  
- Footer: {page_layout['footer']}

Please analyze the relevance of these visual elements to the user goal and optimize the recognition results.
Pay special attention to:
1. Which elements are most likely to help achieve the user goal
2. Element interaction probability scores
3. Suggested operation sequence

Please return optimized JSON results.
        """
        
        try:
            # For vision-enabled models (like GPT-4V), images can be sent directly
            llm_response = await self.call_llm(prompt)
            
            # Parse LLM response and merge results
            # Simplified processing here, should actually parse JSON
            return {
                "visual_elements": visual_elements,
                "page_layout": page_layout,
                "llm_analysis": llm_response,
                "enhanced": True
            }
            
        except Exception as e:
            self.log(f"LLM enhancement failed: {str(e)}", "warning")
            return {
                "visual_elements": visual_elements,
                "page_layout": page_layout,
                "enhanced": False
            }
    
    def combine_with_dom_elements(self, visual_elements: List[Dict], 
                                dom_elements: List[Dict]) -> List[Dict]:
        """Combine visual elements with DOM elements"""
        combined_elements = []
        
        for visual_elem in visual_elements:
            best_match = None
            min_distance = float('inf')
            
            # Find the closest DOM element
            for dom_elem in dom_elements:
                # DOM element coordinate information is needed here
                # Can be obtained through JavaScript getBoundingClientRect()
                distance = self.calculate_element_distance(visual_elem, dom_elem)
                if distance < min_distance:
                    min_distance = distance
                    best_match = dom_elem
            
            # Merge visual and DOM information
            if best_match and min_distance < 50:  # Threshold adjustable
                combined_elem = {
                    **visual_elem,
                    "dom_selector": best_match.get("selector", ""),
                    "dom_attributes": best_match.get("attributes", {}),
                    "confidence": min(visual_elem["confidence"] + 0.2, 1.0),
                    "hybrid_detection": True
                }
                combined_elements.append(combined_elem)
            else:
                # Pure visual element
                visual_elem["hybrid_detection"] = False
                combined_elements.append(visual_elem)
        
        return combined_elements
    
    def calculate_element_distance(self, visual_elem: Dict, dom_elem: Dict) -> float:
        """Calculate distance between visual element and DOM element"""
        # This is a simplified distance calculation
        # Actual implementation requires precise coordinates of DOM elements
        visual_center = visual_elem["center_point"]
        
        # Assume DOM element also has coordinate information
        dom_center = dom_elem.get("center_point", {"x": 0, "y": 0})
        
        dx = visual_center["x"] - dom_center["x"]
        dy = visual_center["y"] - dom_center["y"]
        
        return (dx**2 + dy**2)**0.5