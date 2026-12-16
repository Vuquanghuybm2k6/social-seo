from apps.xenforo_base import XenForoClient

class DiendanItClient(XenForoClient):
    app_name = 'diendan_it'
    base_url = 'https://diendanit.net'

__all__ = ['DiendanItClient']
