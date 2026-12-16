"""Hugging Face Forums (discuss.huggingface.co) app package."""
from apps.discourse_base import DiscourseClient

class HuggingFaceClient(DiscourseClient):
    app_name = "huggingface"
    base_url = "https://discuss.huggingface.co"

__all__ = ["HuggingFaceClient"]
