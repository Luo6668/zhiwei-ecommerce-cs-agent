import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # 兼容原项目的 GEMINI_* 命名，同时支持国内常用的 OpenAI-compatible API。
    # 推荐本地 .env 写法：
    # LLM_API_KEY=你的 DeepSeek 或通义千问 API Key
    # LLM_BASE_URL=https://api.deepseek.com/v1
    # LLM_MODEL=deepseek-chat
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", os.getenv("GEMINI_API_KEY", "EMPTY"))
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", os.getenv("GEMINI_BASE_URL", "https://api.deepseek.com/v1"))
    LLM_MODEL: str = os.getenv("LLM_MODEL", os.getenv("GEMINI_MODEL", "deepseek-chat"))

    # 原项目变量名，保留是为了不大改旧代码。
    GEMINI_API_KEY: str = LLM_API_KEY
    GEMINI_BASE_URL: str = LLM_BASE_URL
    GEMINI_MODEL: str = LLM_MODEL
    
    # 阿里云 DashScope API Key，用于 Qwen-VL 图片解析
    DASHSCOPE_API_KEY: str = os.getenv("DASHSCOPE_API_KEY", "")

    EMBEDDING_MODEL_PATH: str = os.getenv("EMBEDDING_MODEL_PATH", "BAAI/bge-small-zh-v1.5")

    MYSQL_HOST: str = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT: int = int(os.getenv("MYSQL_PORT", "3307"))
    MYSQL_USER: str = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "ecommerce123")
    MYSQL_DATABASE: str = os.getenv("MYSQL_DATABASE", "ecommerce")

    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6381"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "1"))
    REDIS_SESSION_TTL: int = int(os.getenv("REDIS_SESSION_TTL", "3600"))
    MEMORY_WINDOW_SIZE: int = int(os.getenv("MEMORY_WINDOW_SIZE", "10"))

    CHROMA_HOST: str = os.getenv("CHROMA_HOST", "localhost")
    CHROMA_PORT: int = int(os.getenv("CHROMA_PORT", "8001"))
    ENABLE_VECTOR_SEARCH: bool = os.getenv("ENABLE_VECTOR_SEARCH", "false").lower() == "true"

    ES_HOST: str = os.getenv("ES_HOST", "http://localhost:9200")
    ES_INDEX: str = os.getenv("ES_INDEX", "ecommerce_kb")
    ENABLE_ES_SEARCH: bool = os.getenv("ENABLE_ES_SEARCH", "false").lower() == "true"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
