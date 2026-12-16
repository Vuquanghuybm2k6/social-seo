from apps.discourse_base import DiscourseClient

class ElektronautsClient(DiscourseClient):
    app_name = 'elektronauts'
    base_url = 'https://www.elektronauts.com'

__all__ = ['ElektronautsClient']
