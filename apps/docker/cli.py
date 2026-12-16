from apps.cli_base import main_guard
from apps.docker import DockerClient

if __name__ == '__main__':
    main_guard(DockerClient)
