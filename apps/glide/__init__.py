from apps.discourse_base import DiscourseClient

class GlideClient(DiscourseClient):
    app_name = 'glide'
    base_url = 'https://community.glideapps.com'

__all__ = ['GlideClient']
