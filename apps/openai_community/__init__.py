"""OpenAI Community (community.openai.com) app package."""
from apps.discourse_base import DiscourseClient

class OpenAICommunityClient(DiscourseClient):
    app_name = "openai_community"
    base_url = "https://community.openai.com"

__all__ = ["OpenAICommunityClient"]
