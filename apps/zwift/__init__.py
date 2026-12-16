from apps.discourse_base import DiscourseClient

class ZwiftClient(DiscourseClient):
    app_name = 'zwift'
    base_url = 'https://forums.zwift.com'

__all__ = ['ZwiftClient']
