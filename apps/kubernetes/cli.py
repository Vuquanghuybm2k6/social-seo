from apps.cli_base import main_guard
from apps.kubernetes import KubernetesClient

if __name__ == '__main__':
    main_guard(KubernetesClient)
