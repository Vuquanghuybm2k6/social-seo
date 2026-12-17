from apps.xenforo_base import XenForoClient

class CaycanhvietnamClient(XenForoClient):
    app_name = 'caycanhvietnam'
    base_url = 'https://forum.caycanhvietnam.com'

__all__ = ['CaycanhvietnamClient']
