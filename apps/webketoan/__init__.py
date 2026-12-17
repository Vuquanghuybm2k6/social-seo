from apps.xenforo_base import XenForoClient

class WebketoanClient(XenForoClient):
    app_name = 'webketoan'
    base_url = 'https://webketoan.com'

__all__ = ['WebketoanClient']
