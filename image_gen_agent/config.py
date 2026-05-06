import os

LINK_API_KEY = os.getenv("LINK_API_KEY", "")
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gpt-image-2")
LINK_API_BASE_URL = os.getenv("LINK_API_BASE_URL", "https://api.linkapi.org")
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

CLARIFIER_API_KEY = os.getenv("CLARIFIER_API_KEY", LINK_API_KEY)
CLARIFIER_API_BASE_URL = os.getenv("CLARIFIER_API_BASE_URL", "https://api.deepseek.com")
CLARIFIER_MODEL = os.getenv("CLARIFIER_MODEL", "deepseek-v4-flash")
