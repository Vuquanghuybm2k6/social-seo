from apps.discourse_base import DiscourseClient

class PostmanClient(DiscourseClient):
    app_name = 'postman'
    base_url = 'https://community.postman.com'

__all__ = ['PostmanClient']
