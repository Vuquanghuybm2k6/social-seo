from apps.cli_base import main_guard
from apps.manjaro import ManjaroClient

if __name__ == '__main__':
    main_guard(ManjaroClient)
