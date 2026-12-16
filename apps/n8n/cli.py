"""CLI entrypoint for n8n Community."""
from apps.cli_base import main_guard
from apps.n8n import N8nClient

if __name__ == "__main__":
    main_guard(N8nClient)
