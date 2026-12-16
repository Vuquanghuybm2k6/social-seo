from apps.discourse_base import DiscourseClient

class EthereumClient(DiscourseClient):
    app_name = 'ethereum'
    base_url = 'https://ethereum-magicians.org'

__all__ = ['EthereumClient']
