from apps.wordpress_base import WordPressClient

class ThachphamClient(WordPressClient):
    app_name = 'thachpham'
    base_url = 'https://thachpham.com'

__all__ = ['ThachphamClient']
