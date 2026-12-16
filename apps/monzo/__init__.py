from apps.discourse_base import DiscourseClient

class MonzoClient(DiscourseClient):
    app_name = 'monzo'
    base_url = 'https://community.monzo.com'

__all__ = ['MonzoClient']
