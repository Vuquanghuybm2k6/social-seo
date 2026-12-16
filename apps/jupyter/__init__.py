from apps.discourse_base import DiscourseClient

class JupyterClient(DiscourseClient):
    app_name = 'jupyter'
    base_url = 'https://discourse.jupyter.org'

__all__ = ['JupyterClient']
