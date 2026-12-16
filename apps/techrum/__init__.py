from apps.xenforo_base import XenForoClient

class TechrumClient(XenForoClient):
    app_name = 'techrum'
    base_url = 'https://www.techrum.vn'

__all__ = ['TechrumClient']
