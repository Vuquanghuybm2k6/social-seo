from apps.cli_base import main_guard
from apps.swapd import SwapdClient

if __name__ == '__main__':
    main_guard(SwapdClient)
