"""CLI entrypoint for Hacker News app."""
from apps.cli_base import main_guard
from apps.hackernews.client import HackerNewsClient

if __name__ == "__main__":
    main_guard(HackerNewsClient)
