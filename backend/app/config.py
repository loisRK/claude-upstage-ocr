import os
from pathlib import Path
from dotenv import load_dotenv

# backend/.env 로드
load_dotenv(Path(__file__).parent.parent / ".env")

UPSTAGE_API_KEY: str = os.getenv("UPSTAGE_API_KEY", "")

if not UPSTAGE_API_KEY:
    import warnings
    warnings.warn("UPSTAGE_API_KEY가 설정되지 않았습니다. backend/.env를 확인하세요.")
