"""CLI entrypoint for Diễn đàn Vibe Code."""
from apps.cli_base import main_guard
from apps.vibecode import VibeCodeClient

if __name__ == "__main__":
    main_guard(VibeCodeClient)
