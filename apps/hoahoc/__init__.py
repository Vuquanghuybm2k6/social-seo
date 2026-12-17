from apps.wordpress_base import WordPressClient

class HoahocClient(WordPressClient):
    app_name = 'hoahoc'
    base_url = 'https://hoahoc.org'

__all__ = ['HoahocClient']
