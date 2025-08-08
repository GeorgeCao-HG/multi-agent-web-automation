import asyncio
from typing import List, Dict, Any, Optional, Tuple
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
import base64
from datetime import datetime

class BrowserController:
    """Browser Controller - Control browser using Selenium"""
    
    def __init__(self):
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None
        self.is_started = False
        
    async def start(self, headless: bool = True, window_size: Tuple[int, int] = (1920, 1080)):
        """Start browser"""
        if self.is_started:
            return
        
        try:
            chrome_options = Options()
            
            if headless:
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument(f"--window-size={window_size[0]},{window_size[1]}")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--allow-running-insecure-content")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-images")  # Speed up loading
            
            # Set user agent
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.wait = WebDriverWait(self.driver, 10)
            self.is_started = True
            
            print("Browser started")
            
        except Exception as e:
            print(f"启动浏览器失败: {str(e)}")
            raise
    
    async def navigate(self, url: str, timeout: int = 30) -> bool:
        """导航到指定URL"""
        if not self.is_started:
            await self.start()
        
        try:
            self.driver.get(url)
            
            # 等待页面加载完成
            WebDriverWait(self.driver, timeout).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            return True
            
        except TimeoutException:
            print(f"页面加载超时: {url}")
            return False
        except Exception as e:
            print(f"导航失败: {str(e)}")
            return False
    
    async def get_page_source(self) -> str:
        """获取页面源代码"""
        if not self.driver:
            return ""
        
        return self.driver.page_source
    
    async def get_title(self) -> str:
        """获取页面标题"""
        if not self.driver:
            return ""
        
        return self.driver.title
    
    async def get_current_url(self) -> str:
        """获取当前URL"""
        if not self.driver:
            return ""
        
        return self.driver.current_url
    
    async def find_element(self, selector: str, by: str = "css") -> Optional[Any]:
        """查找元素"""
        if not self.driver:
            return None
        
        try:
            if by == "css":
                element = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
            elif by == "xpath":
                element = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
            elif by == "id":
                element = self.wait.until(
                    EC.presence_of_element_located((By.ID, selector))
                )
            else:
                return None
            
            return element
            
        except TimeoutException:
            print(f"元素未找到: {selector}")
            return None
    
    async def click_element(self, selector: str, by: str = "css", timeout: int = 10) -> bool:
        """点击元素"""
        try:
            element = await self.find_element(selector, by)
            if not element:
                return False
            
            # 确保元素可点击
            WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(element)
            )
            
            # 滚动到元素可见
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            await asyncio.sleep(0.5)
            
            # 点击元素
            element.click()
            
            return True
            
        except Exception as e:
            print(f"点击元素失败: {str(e)}")
            return False
    
    async def input_text(self, selector: str, text: str, by: str = "css", clear_first: bool = True) -> bool:
        """在输入框中输入文本"""
        try:
            element = await self.find_element(selector, by)
            if not element:
                return False
            
            if clear_first:
                element.clear()
            
            element.send_keys(text)
            
            return True
            
        except Exception as e:
            print(f"输入文本失败: {str(e)}")
            return False
    
    async def select_option(self, selector: str, option_text: str, by: str = "css") -> bool:
        """在下拉框中选择选项"""
        try:
            from selenium.webdriver.support.ui import Select
            
            element = await self.find_element(selector, by)
            if not element:
                return False
            
            select = Select(element)
            select.select_by_visible_text(option_text)
            
            return True
            
        except Exception as e:
            print(f"选择选项失败: {str(e)}")
            return False
    
    async def scroll_page(self, direction: str = "down", amount: int = 300) -> bool:
        """滚动页面"""
        try:
            if direction == "down":
                self.driver.execute_script(f"window.scrollBy(0, {amount});")
            elif direction == "up":
                self.driver.execute_script(f"window.scrollBy(0, -{amount});")
            elif direction == "top":
                self.driver.execute_script("window.scrollTo(0, 0);")
            elif direction == "bottom":
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            await asyncio.sleep(0.5)  # 等待滚动完成
            return True
            
        except Exception as e:
            print(f"滚动页面失败: {str(e)}")
            return False
    
    async def take_screenshot(self, filename: Optional[str] = None) -> str:
        """截图"""
        if not self.driver:
            return ""
        
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            # 确保screenshots目录存在
            os.makedirs("screenshots", exist_ok=True)
            filepath = os.path.join("screenshots", filename)
            
            self.driver.save_screenshot(filepath)
            
            return filepath
            
        except Exception as e:
            print(f"截图失败: {str(e)}")
            return ""
    
    async def execute_script(self, script: str) -> Any:
        """执行JavaScript代码"""
        if not self.driver:
            return None
        
        try:
            return self.driver.execute_script(script)
        except Exception as e:
            print(f"执行脚本失败: {str(e)}")
            return None
    
    async def wait_for_element(self, selector: str, by: str = "css", timeout: int = 10) -> bool:
        """等待元素出现"""
        try:
            if by == "css":
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
            elif by == "xpath":
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
            elif by == "id":
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((By.ID, selector))
                )
            
            return True
            
        except TimeoutException:
            return False
    
    async def get_element_text(self, selector: str, by: str = "css") -> str:
        """获取元素文本"""
        element = await self.find_element(selector, by)
        if element:
            return element.text
        return ""
    
    async def get_element_attribute(self, selector: str, attribute: str, by: str = "css") -> str:
        """获取元素属性"""
        element = await self.find_element(selector, by)
        if element:
            return element.get_attribute(attribute) or ""
        return ""
    
    async def is_element_visible(self, selector: str, by: str = "css") -> bool:
        """检查元素是否可见"""
        try:
            element = await self.find_element(selector, by)
            if element:
                return element.is_displayed()
            return False
        except:
            return False
    
    async def execute_action_sequence(self, actions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """执行动作序列"""
        results = []
        
        for i, action in enumerate(actions):
            action_type = action.get("type", "")
            target = action.get("target", {})
            operation = action.get("operation", {})
            
            print(f"执行动作 {i+1}/{len(actions)}: {action_type}")
            
            result = {
                "step": i + 1,
                "action_type": action_type,
                "success": False,
                "message": "",
                "timestamp": datetime.now().isoformat()
            }
            
            try:
                if action_type == "click":
                    success = await self.click_element(target.get("selector", ""))
                    result["success"] = success
                    result["message"] = "点击成功" if success else "点击失败"
                
                elif action_type == "input":
                    text = operation.get("parameters", {}).get("value", "")
                    success = await self.input_text(target.get("selector", ""), text)
                    result["success"] = success
                    result["message"] = f"输入文本: {text}" if success else "输入失败"
                
                elif action_type == "select":
                    option = operation.get("parameters", {}).get("option", "")
                    success = await self.select_option(target.get("selector", ""), option)
                    result["success"] = success
                    result["message"] = f"选择选项: {option}" if success else "选择失败"
                
                elif action_type == "navigate":
                    url = operation.get("parameters", {}).get("url", "")
                    success = await self.navigate(url)
                    result["success"] = success
                    result["message"] = f"导航到: {url}" if success else "导航失败"
                
                elif action_type == "wait":
                    timeout = operation.get("parameters", {}).get("timeout", 2000) / 1000
                    await asyncio.sleep(timeout)
                    result["success"] = True
                    result["message"] = f"等待 {timeout} 秒"
                
                elif action_type == "scroll":
                    direction = operation.get("parameters", {}).get("scroll_direction", "down")
                    amount = operation.get("parameters", {}).get("scroll_amount", 300)
                    success = await self.scroll_page(direction, amount)
                    result["success"] = success
                    result["message"] = f"滚动: {direction}" if success else "滚动失败"
                
                elif action_type == "screenshot":
                    filepath = await self.take_screenshot()
                    result["success"] = bool(filepath)
                    result["message"] = f"截图保存: {filepath}" if filepath else "截图失败"
                    result["data"] = {"screenshot_path": filepath}
                
                else:
                    result["message"] = f"未知的动作类型: {action_type}"
                
            except Exception as e:
                result["success"] = False
                result["message"] = f"执行错误: {str(e)}"
            
            results.append(result)
            
            # 动作间添加小延迟
            await asyncio.sleep(0.5)
        
        return results
    
    async def close(self):
        """关闭浏览器"""
        if self.driver:
            try:
                self.driver.quit()
                self.is_started = False
                print("浏览器已关闭")
            except Exception as e:
                print(f"关闭浏览器时出错: {str(e)}")
    
    def __del__(self):
        """析构函数"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass