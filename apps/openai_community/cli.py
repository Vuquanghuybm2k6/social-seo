"""CLI entrypoint for OpenAI Community."""
from apps.cli_base import main_guard
from apps.openai_community import OpenAICommunityClient

if __name__ == "__main__":
    main_guard(OpenAICommunityClient)
