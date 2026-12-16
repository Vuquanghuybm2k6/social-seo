"""CLI entrypoint for Dạy Nhau Học app."""
from apps.cli_base import main_guard
from apps.daynhauhoc.client import DayNhauHocClient

if __name__ == "__main__":
    main_guard(DayNhauHocClient)
