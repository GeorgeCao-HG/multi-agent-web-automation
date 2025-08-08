# 计算机视觉功能设置指南

本指南将帮助您配置和优化系统的计算机视觉功能。

## 📋 依赖安装

### 基础依赖
```bash
pip install opencv-python numpy scipy scikit-image
```

### OCR文字识别（可选）
```bash
# Tesseract OCR
pip install pytesseract

# EasyOCR（推荐）
pip install easyocr
```

### 系统依赖

#### Windows
```bash
# Tesseract需要额外安装
# 1. 下载并安装 Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
# 2. 添加到PATH环境变量
```

#### macOS
```bash
brew install tesseract
```

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install libtesseract-dev
```

## 🔧 配置选项

### 环境变量配置
```bash
# 可选：指定Tesseract路径（Windows）
export TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe

# 计算机视觉功能开关
export ENABLE_COMPUTER_VISION=true

# 视觉检测置信度阈值
export VISION_CONFIDENCE_THRESHOLD=0.7

# 图像处理质量
export IMAGE_PROCESSING_QUALITY=medium  # low|medium|high
```

### 后端配置文件
在 `backend/config.py` 中添加：

```python
class VisionConfig:
    # 启用计算机视觉
    ENABLED: bool = os.getenv("ENABLE_COMPUTER_VISION", "true").lower() == "true"
    
    # 置信度阈值
    CONFIDENCE_THRESHOLD: float = float(os.getenv("VISION_CONFIDENCE_THRESHOLD", "0.7"))
    
    # 图像处理配置
    IMAGE_QUALITY: str = os.getenv("IMAGE_PROCESSING_QUALITY", "medium")
    
    # OCR配置
    TESSERACT_PATH: str = os.getenv("TESSERACT_CMD", "tesseract")
    ENABLE_OCR: bool = os.getenv("ENABLE_OCR", "true").lower() == "true"
    
    # 图像预处理
    ENABLE_IMAGE_PREPROCESSING: bool = True
    RESIZE_IMAGES: bool = True
    MAX_IMAGE_SIZE: tuple = (1920, 1080)
```

## 🚀 功能测试

### 测试脚本
创建 `test_vision.py` 来测试计算机视觉功能：

```python
import asyncio
from backend.agents.vision_agent import VisionAgent
from backend.models.workflow import AgentConfig

async def test_vision():
    # 创建配置
    config = AgentConfig(
        model="gpt-4o-mini",
        description="测试计算机视觉",
        temperature=0.7,
        max_tokens=2000
    )
    
    # 创建视觉智能体
    agent = VisionAgent("test_vision", config)
    
    # 测试数据
    test_data = {
        "screenshot_path": "test_screenshot.png",  # 需要提供测试截图
        "goal": "找到登录按钮"
    }
    
    # 执行测试
    result = await agent.execute(test_data, {})
    print("视觉检测结果:", result)

if __name__ == "__main__":
    asyncio.run(test_vision())
```

### 运行测试
```bash
cd multi-agent-web-automation
python test_vision.py
```

## 📈 性能优化

### 1. 图像预处理
```python
# 在 vision_agent.py 中添加预处理
def preprocess_image(self, image):
    # 调整图像大小
    if image.shape[0] > 1080 or image.shape[1] > 1920:
        image = cv2.resize(image, (1920, 1080))
    
    # 降噪
    image = cv2.medianBlur(image, 3)
    
    # 增强对比度
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    l = clahe.apply(l)
    image = cv2.merge([l, a, b])
    image = cv2.cvtColor(image, cv2.COLOR_LAB2BGR)
    
    return image
```

### 2. 缓存机制
```python
# 添加结果缓存
import hashlib
import pickle

class VisionCache:
    def __init__(self):
        self.cache = {}
    
    def get_cache_key(self, image):
        # 基于图像内容生成缓存键
        return hashlib.md5(image.tobytes()).hexdigest()
    
    def get(self, key):
        return self.cache.get(key)
    
    def set(self, key, value):
        self.cache[key] = value
```

### 3. 并行处理
```python
import concurrent.futures

async def parallel_vision_analysis(self, image, user_goal):
    with concurrent.futures.ThreadPoolExecutor() as executor:
        # 并行执行不同的检测任务
        button_future = executor.submit(self.detect_buttons, image)
        input_future = executor.submit(self.detect_input_fields, image)
        text_future = executor.submit(self.detect_text_regions, image)
        
        # 收集结果
        buttons = button_future.result()
        inputs = input_future.result()
        texts = text_future.result()
        
        return buttons + inputs + texts
```

## 🎯 使用最佳实践

### 1. 选择合适的检测方法
```python
# 根据页面类型选择检测策略
def choose_detection_strategy(self, page_type):
    if page_type == "static_form":
        return "dom_only"
    elif page_type == "dynamic_spa":
        return "hybrid"
    elif page_type == "canvas_game":
        return "vision_only"
    else:
        return "hybrid"  # 默认使用混合模式
```

### 2. 置信度调整
```python
# 根据元素类型调整置信度阈值
def get_confidence_threshold(self, element_type):
    thresholds = {
        "button": 0.8,      # 按钮要求高置信度
        "input": 0.7,       # 输入框中等置信度
        "text": 0.5,        # 文本区域低置信度
        "image": 0.6        # 图像中等置信度
    }
    return thresholds.get(element_type, 0.7)
```

### 3. 错误处理
```python
async def robust_vision_analysis(self, image, goal):
    try:
        # 尝试高质量分析
        result = await self.high_quality_analysis(image, goal)
        if result["confidence"] > 0.8:
            return result
    except Exception as e:
        self.log(f"高质量分析失败: {str(e)}")
    
    try:
        # 回退到中等质量
        result = await self.medium_quality_analysis(image, goal)
        if result["confidence"] > 0.6:
            return result
    except Exception as e:
        self.log(f"中等质量分析失败: {str(e)}")
    
    # 最后回退到基础分析
    return await self.basic_analysis(image, goal)
```

## 🔍 故障排除

### 常见问题

1. **OpenCV安装失败**
```bash
# 尝试不同的安装方法
pip install --upgrade pip
pip install opencv-python-headless  # 无GUI版本
```

2. **Tesseract路径问题**
```bash
# 检查Tesseract安装
tesseract --version

# 在Python中设置路径
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

3. **内存使用过高**
```python
# 图像处理后及时释放内存
import gc

def process_large_image(self, image_path):
    image = cv2.imread(image_path)
    result = self.analyze_image(image)
    
    # 显式删除大对象
    del image
    gc.collect()
    
    return result
```

4. **检测准确性低**
- 检查图像质量
- 调整置信度阈值
- 尝试图像预处理
- 使用混合检测模式

### 调试工具
```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 保存中间处理结果
def debug_save_images(self, image, stage_name):
    if self.debug_mode:
        cv2.imwrite(f"debug_{stage_name}.png", image)
```

## 📞 获取帮助

如果您在配置计算机视觉功能时遇到问题：

1. 检查本文档的故障排除部分
2. 查看系统日志以获取详细错误信息
3. 在GitHub Issues中搜索相关问题
4. 提交新的Issue并附上详细的错误信息和系统配置

## 🔄 版本兼容性

| 功能 | 最低版本要求 |
|------|-------------|
| OpenCV | 4.5.0+ |
| NumPy | 1.20.0+ |
| Python | 3.8+ |
| Tesseract | 4.0+ |
| EasyOCR | 1.6+ |

定期更新这些依赖以获得最佳性能和新功能。