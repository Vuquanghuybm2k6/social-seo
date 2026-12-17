from apps.xenforo_base import XenForoClient

class VietdesignerClient(XenForoClient):
    app_name = 'vietdesigner'
    base_url = 'https://forum.vietdesigner.net'

__all__ = ['VietdesignerClient']
