"""CarTalk Community (community.cartalk.com) app package."""
from apps.discourse_base import DiscourseClient

class CarTalkClient(DiscourseClient):
    app_name = "cartalk"
    base_url = "https://community.cartalk.com"

__all__ = ["CarTalkClient"]
