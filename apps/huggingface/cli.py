"""CLI entrypoint for Hugging Face Forums."""
from apps.cli_base import main_guard
from apps.huggingface import HuggingFaceClient

if __name__ == "__main__":
    main_guard(HuggingFaceClient)
