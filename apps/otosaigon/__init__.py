from apps.xenforo_base import XenForoClient

class OtosaigonClient(XenForoClient):
    app_name = 'otosaigon'
    base_url = 'https://www.otosaigon.com'

__all__ = ['OtosaigonClient']
