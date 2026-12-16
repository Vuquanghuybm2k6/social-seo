from apps.discourse_base import DiscourseClient

class FedoraClient(DiscourseClient):
    app_name = 'fedora'
    base_url = 'https://discussion.fedoraproject.org'

__all__ = ['FedoraClient']
