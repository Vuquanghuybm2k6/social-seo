from apps.wordpress_base import WordPressClient

class HocvalamClient(WordPressClient):
    app_name = 'hocvalam'
    base_url = 'https://hocvalam.vn'

__all__ = ['HocvalamClient']
