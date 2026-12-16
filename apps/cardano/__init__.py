from apps.discourse_base import DiscourseClient

class CardanoClient(DiscourseClient):
    app_name = 'cardano'
    base_url = 'https://forum.cardano.org'

__all__ = ['CardanoClient']
