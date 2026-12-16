"""CLI entrypoint for Tinh tế app."""
from apps.cli_base import main_guard
from apps.tinhte.client import TinhteClient

if __name__ == "__main__":
    main_guard(TinhteClient)
