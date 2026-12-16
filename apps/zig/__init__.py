from apps.discourse_base import DiscourseClient

class ZigClient(DiscourseClient):
    app_name = 'zig'
    base_url = 'https://ziggit.dev'

__all__ = ['ZigClient']
