from apps.cli_base import main_guard
from apps.ethereum import EthereumClient

if __name__ == '__main__':
    main_guard(EthereumClient)
