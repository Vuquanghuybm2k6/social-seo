"""CLI entrypoint for LangChain Forum."""
from apps.cli_base import main_guard
from apps.langchain import LangChainClient

if __name__ == "__main__":
    main_guard(LangChainClient)
