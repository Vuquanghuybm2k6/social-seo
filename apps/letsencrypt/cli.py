from apps.cli_base import main_guard
from apps.letsencrypt import LetsencryptClient

if __name__ == '__main__':
    main_guard(LetsencryptClient)
