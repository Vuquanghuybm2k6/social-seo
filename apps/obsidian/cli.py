from apps.cli_base import main_guard
from apps.obsidian import ObsidianClient

if __name__ == '__main__':
    main_guard(ObsidianClient)
