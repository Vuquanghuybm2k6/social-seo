from apps.cli_base import main_guard
from apps.jupyter import JupyterClient

if __name__ == '__main__':
    main_guard(JupyterClient)
