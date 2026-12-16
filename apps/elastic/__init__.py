from apps.discourse_base import DiscourseClient

class ElasticClient(DiscourseClient):
    app_name = 'elastic'
    base_url = 'https://discuss.elastic.co'

__all__ = ['ElasticClient']
