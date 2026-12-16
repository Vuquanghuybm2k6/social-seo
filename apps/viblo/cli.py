"""CLI entrypoint for Viblo app."""
from apps.cli_base import main_guard
from apps.viblo.client import VibloClient

if __name__ == "__main__":
    main_guard(VibloClient)
