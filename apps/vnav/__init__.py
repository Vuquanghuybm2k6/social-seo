from apps.xenforo_base import XenForoClient

class VnavClient(XenForoClient):
    app_name = 'vnav'
    base_url = 'https://vnav.vn'

__all__ = ['VnavClient']
