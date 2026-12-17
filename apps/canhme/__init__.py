from apps.wordpress_base import WordPressClient

class CanhmeClient(WordPressClient):
    app_name = 'canhme'
    base_url = 'https://canhme.com'

__all__ = ['CanhmeClient']
