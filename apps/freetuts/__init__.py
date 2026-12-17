from apps.wordpress_base import WordPressClient

class FreetutsClient(WordPressClient):
    app_name = 'freetuts'
    base_url = 'https://freetuts.net'

__all__ = ['FreetutsClient']
