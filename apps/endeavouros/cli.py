from apps.cli_base import main_guard
from apps.endeavouros import EndeavourosClient

if __name__ == '__main__':
    main_guard(EndeavourosClient)
