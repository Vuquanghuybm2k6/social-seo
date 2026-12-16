from apps.discourse_base import DiscourseClient

class GrafanaClient(DiscourseClient):
    app_name = 'grafana'
    base_url = 'https://community.grafana.com'

__all__ = ['GrafanaClient']
