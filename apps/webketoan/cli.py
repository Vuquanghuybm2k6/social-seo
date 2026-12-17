from apps.cli_base import main_guard
from apps.webketoan import WebketoanClient

if __name__ == '__main__':
    main_guard(WebketoanClient)
