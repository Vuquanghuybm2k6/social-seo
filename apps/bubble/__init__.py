from apps.discourse_base import DiscourseClient

class BubbleClient(DiscourseClient):
    app_name = 'bubble'
    base_url = 'https://forum.bubble.io'

__all__ = ['BubbleClient']
