"""LangChain Forum (forum.langchain.com) app package."""
from apps.discourse_base import DiscourseClient

class LangChainClient(DiscourseClient):
    app_name = "langchain"
    base_url = "https://forum.langchain.com"

__all__ = ["LangChainClient"]
