from apps.cli_base import main_guard
from apps.vietnix import VietnixClient

if __name__ == '__main__':
    main_guard(VietnixClient)
