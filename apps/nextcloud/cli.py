from apps.cli_base import main_guard
from apps.nextcloud import NextcloudClient

if __name__ == '__main__':
    main_guard(NextcloudClient)
