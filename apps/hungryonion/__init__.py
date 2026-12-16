"""Hungry Onion (www.hungryonion.org) app package."""
from apps.discourse_base import DiscourseClient

class HungryOnionClient(DiscourseClient):
    app_name = "hungryonion"
    base_url = "https://www.hungryonion.org"

__all__ = ["HungryOnionClient"]
