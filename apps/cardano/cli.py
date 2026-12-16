from apps.cli_base import main_guard
from apps.cardano import CardanoClient

if __name__ == '__main__':
    main_guard(CardanoClient)
