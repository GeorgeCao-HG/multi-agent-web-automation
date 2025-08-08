import os
from typing import Optional

class Config:
    """Application configuration class"""
    
    # OpenAI API configuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    # Browser configuration
    BROWSER_HEADLESS: bool = os.getenv("BROWSER_HEADLESS", "true").lower() == "true"
    BROWSER_WINDOW_WIDTH: int = int(os.getenv("BROWSER_WINDOW_WIDTH", "1920"))
    BROWSER_WINDOW_HEIGHT: int = int(os.getenv("BROWSER_WINDOW_HEIGHT", "1080"))
    
    # Server configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    
    # Logging configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "app.log")
    
    # Execution configuration
    MAX_EXECUTION_TIME: int = int(os.getenv("MAX_EXECUTION_TIME", "300"))
    MAX_CONCURRENT_EXECUTIONS: int = int(os.getenv("MAX_CONCURRENT_EXECUTIONS", "3"))
    
    # File paths
    SCREENSHOTS_DIR: str = "screenshots"
    LOGS_DIR: str = "logs"
    
    @classmethod
    def get_openai_api_key(cls) -> Optional[str]:
        """Get OpenAI API key"""
        return cls.OPENAI_API_KEY
    
    @classmethod
    def is_development(cls) -> bool:
        """Check if in development environment"""
        return cls.DEBUG