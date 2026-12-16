from apps.discourse_base import DiscourseClient

class ManjaroClient(DiscourseClient):
    app_name = 'manjaro'
    base_url = 'https://forum.manjaro.org'

__all__ = ['ManjaroClient']
