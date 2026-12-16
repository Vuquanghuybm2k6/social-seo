from apps.xenforo_base import XenForoClient

class HandheldClient(XenForoClient):
    app_name = 'handheld'
    base_url = 'https://www.handheld.com.vn'

__all__ = ['HandheldClient']
