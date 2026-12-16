from apps.discourse_base import DiscourseClient

class MozillaClient(DiscourseClient):
    app_name = 'mozilla'
    base_url = 'https://discourse.mozilla.org'

__all__ = ['MozillaClient']
