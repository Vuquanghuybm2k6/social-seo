from apps.discourse_base import DiscourseClient

class UnityClient(DiscourseClient):
    app_name = 'unity'
    base_url = 'https://discussions.unity.com'

__all__ = ['UnityClient']
