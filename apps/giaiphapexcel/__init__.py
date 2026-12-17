from apps.xenforo_base import XenForoClient

class GiaiphapexcelClient(XenForoClient):
    app_name = 'giaiphapexcel'
    base_url = 'https://www.giaiphapexcel.com/diendan'

__all__ = ['GiaiphapexcelClient']
