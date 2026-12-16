from apps.cli_base import main_guard
from apps.grafana import GrafanaClient

if __name__ == '__main__':
    main_guard(GrafanaClient)
