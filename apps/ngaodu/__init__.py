from apps.xenforo_base import XenForoClient

class NgaoduClient(XenForoClient):
    app_name = 'ngaodu'
    base_url = 'https://ngaodu.vn'

__all__ = ['NgaoduClient']
