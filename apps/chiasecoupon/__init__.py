from apps.wordpress_base import WordPressClient

class ChiasecouponClient(WordPressClient):
    app_name = 'chiasecoupon'
    base_url = 'https://chiasecoupon.com'

__all__ = ['ChiasecouponClient']
