from apps.cli_base import main_guard
from apps.vnav import VnavClient

if __name__ == '__main__':
    main_guard(VnavClient)
