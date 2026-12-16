from apps.discourse_base import DiscourseClient

class SwapdClient(DiscourseClient):
    app_name = 'swapd'
    base_url = 'https://swapd.co'

__all__ = ['SwapdClient']
