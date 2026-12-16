from apps.cli_base import main_guard
from apps.zwift import ZwiftClient

if __name__ == '__main__':
    main_guard(ZwiftClient)
