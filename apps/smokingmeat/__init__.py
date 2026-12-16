from apps.xenforo_base import XenForoClient

class SmokingmeatClient(XenForoClient):
    app_name = 'smokingmeat'
    base_url = 'https://www.smokingmeatforums.com'

__all__ = ['SmokingmeatClient']
