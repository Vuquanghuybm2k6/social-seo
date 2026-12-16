from apps.cli_base import main_guard
from apps.ubuntu import UbuntuClient

if __name__ == '__main__':
    main_guard(UbuntuClient)
