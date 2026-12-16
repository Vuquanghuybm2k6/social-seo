from apps.cli_base import main_guard
from apps.cartalk import CarTalkClient

if __name__ == "__main__":
    main_guard(CarTalkClient)
