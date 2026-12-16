from apps.cli_base import main_guard
from apps.shopify import ShopifyClient

if __name__ == "__main__":
    main_guard(ShopifyClient)
