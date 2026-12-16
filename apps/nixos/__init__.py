from apps.discourse_base import DiscourseClient

class NixosClient(DiscourseClient):
    app_name = 'nixos'
    base_url = 'https://discourse.nixos.org'

__all__ = ['NixosClient']
