import os

LINK_API_KEY = os.getenv("LINK_API_KEY", "")
CLARIFIER_MODEL = os.getenv("CLARIFIER_MODEL", "gemini-3.1-flash-lite-preview-thinking-minimal")
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gpt-image-2")
LINK_API_BASE_URL = os.getenv("LINK_API_BASE_URL", "https://api.linkapi.org")
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
