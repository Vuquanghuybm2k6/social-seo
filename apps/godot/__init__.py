from apps.discourse_base import DiscourseClient

class GodotClient(DiscourseClient):
    app_name = 'godot'
    base_url = 'https://forum.godotengine.org'

__all__ = ['GodotClient']
