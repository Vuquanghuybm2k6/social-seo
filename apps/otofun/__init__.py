from apps.xenforo_base import XenForoClient

class OtofunClient(XenForoClient):
    app_name = 'otofun'
    base_url = 'https://www.otofun.net.vn'

__all__ = ['OtofunClient']
