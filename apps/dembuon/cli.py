from apps.cli_base import main_guard
from apps.dembuon import DemBuonClient

if __name__ == "__main__":
    main_guard(DemBuonClient)
