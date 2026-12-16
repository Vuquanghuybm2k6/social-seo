from apps.cli_base import main_guard
from apps.handheld import HandheldClient

if __name__ == '__main__':
    main_guard(HandheldClient)
