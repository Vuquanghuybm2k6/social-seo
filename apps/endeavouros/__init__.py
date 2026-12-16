from apps.discourse_base import DiscourseClient

class EndeavourosClient(DiscourseClient):
    app_name = 'endeavouros'
    base_url = 'https://forum.endeavouros.com'

__all__ = ['EndeavourosClient']
