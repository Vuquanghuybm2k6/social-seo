"""CLI entrypoint for VN-Zoom app."""
from apps.cli_base import main_guard
from apps.vnzoom.client import VnZoomClient

if __name__ == "__main__":
    main_guard(VnZoomClient)
