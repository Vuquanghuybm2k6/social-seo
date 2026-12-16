from apps.discourse_base import DiscourseClient

class NextcloudClient(DiscourseClient):
    app_name = 'nextcloud'
    base_url = 'https://help.nextcloud.com'

__all__ = ['NextcloudClient']
