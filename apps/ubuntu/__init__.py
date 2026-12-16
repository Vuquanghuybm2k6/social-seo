from apps.discourse_base import DiscourseClient

class UbuntuClient(DiscourseClient):
    app_name = 'ubuntu'
    base_url = 'https://discourse.ubuntu.com'

__all__ = ['UbuntuClient']
