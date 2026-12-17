from apps.cli_base import main_guard
from apps.hocvalam import HocvalamClient

if __name__ == '__main__':
    main_guard(HocvalamClient)
