"""Diễn đàn Vibe Code (diendanvibecode.com) app package."""
from apps.xenforo_base import XenForoClient

class VibeCodeClient(XenForoClient):
    app_name = "vibecode"
    base_url = "https://diendanvibecode.com"

__all__ = ["VibeCodeClient"]
