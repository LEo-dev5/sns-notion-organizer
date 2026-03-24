import os
from pathlib import Path
from dotenv import load_dotenv


def load_config() -> dict:
    """
    .env 파일에서 환경변수를 로드하고 필수 키를 검증한다.
    반환값: {"anthropic_api_key": ..., "notion_api_key": ..., "notion_database_id": ...}
    누락된 키가 있으면 ValueError를 발생시킨다.
    """
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)

    required_keys = {
        "anthropic_api_key": "ANTHROPIC_API_KEY",
        "notion_api_key": "NOTION_API_KEY",
        "notion_database_id": "NOTION_DATABASE_ID",
    }

    config = {}
    missing = []

    for config_key, env_key in required_keys.items():
        value = os.getenv(env_key, "").strip()
        if not value:
            missing.append(env_key)
        config[config_key] = value

    if missing:
        raise ValueError(
            f"필수 환경변수가 누락됐습니다: {', '.join(missing)}\n"
            f".env 파일을 확인하거나 .env.example을 참고하여 값을 입력해주세요."
        )

    return config
