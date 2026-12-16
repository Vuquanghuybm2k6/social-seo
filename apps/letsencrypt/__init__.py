from apps.discourse_base import DiscourseClient

class LetsencryptClient(DiscourseClient):
    app_name = 'letsencrypt'
    base_url = 'https://community.letsencrypt.org'

__all__ = ['LetsencryptClient']
