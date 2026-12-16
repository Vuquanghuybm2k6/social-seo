from apps.cli_base import main_guard
from apps.nixos import NixosClient

if __name__ == '__main__':
    main_guard(NixosClient)
