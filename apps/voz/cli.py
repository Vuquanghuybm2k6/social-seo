"""CLI entrypoint for VOZ app."""
from apps.cli_base import main_guard
from apps.voz.client import VozClient

if __name__ == "__main__":
    main_guard(VozClient)
