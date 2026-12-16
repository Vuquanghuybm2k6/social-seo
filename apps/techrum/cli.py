from apps.cli_base import main_guard
from apps.techrum import TechrumClient

if __name__ == '__main__':
    main_guard(TechrumClient)
