"""Shopify Community (community.shopify.com) app package."""
from apps.discourse_base import DiscourseClient

class ShopifyClient(DiscourseClient):
    app_name = "shopify"
    base_url = "https://community.shopify.com"

__all__ = ["ShopifyClient"]
