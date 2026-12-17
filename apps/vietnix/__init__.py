from apps.wordpress_base import WordPressClient

class VietnixClient(WordPressClient):
    app_name = 'vietnix'
    base_url = 'https://vietnix.vn'

__all__ = ['VietnixClient']
