from apps.discourse_base import DiscourseClient

class BlenderClient(DiscourseClient):
    app_name = 'blender'
    base_url = 'https://blenderartists.org'

__all__ = ['BlenderClient']
