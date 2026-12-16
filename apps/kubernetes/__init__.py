from apps.discourse_base import DiscourseClient

class KubernetesClient(DiscourseClient):
    app_name = 'kubernetes'
    base_url = 'https://discuss.kubernetes.io'

__all__ = ['KubernetesClient']
