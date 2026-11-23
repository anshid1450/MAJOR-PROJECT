import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
    APP_NAME: str = "CyberSentinel AI"
    APP_VERSION: str = "1.0.0"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./cybersentinel.db")
    
    # AI Configuration
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "deterministic")  # "deterministic", "gemini", "openai"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    
    # Execution Limits & Safety (Tuned for maximum responsiveness)
    MAX_CONCURRENT_CHECKS: int = int(os.getenv("MAX_CONCURRENT_CHECKS", "10"))
    DEFAULT_TIMEOUT_SECONDS: float = float(os.getenv("DEFAULT_TIMEOUT_SECONDS", "5.0"))
    MAX_RESPONSE_SIZE_BYTES: int = int(os.getenv("MAX_RESPONSE_SIZE_BYTES", "2097152")) # 2 MB
    MAX_REDIRECT_HOPS: int = int(os.getenv("MAX_REDIRECT_HOPS", "5"))
    ALLOW_LOCAL_TARGETS: bool = os.getenv("ALLOW_LOCAL_TARGETS", "false").lower() in ("true", "1", "yes")

settings = Settings()
