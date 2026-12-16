from apps.discourse_base import DiscourseClient

class GnomeClient(DiscourseClient):
    app_name = 'gnome'
    base_url = 'https://discourse.gnome.org'

__all__ = ['GnomeClient']
