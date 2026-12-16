from apps.discourse_base import DiscourseClient

class PythonOrgClient(DiscourseClient):
    app_name = 'python_org'
    base_url = 'https://discuss.python.org'

__all__ = ['PythonOrgClient']
