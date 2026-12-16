from apps.cli_base import main_guard
from apps.elastic import ElasticClient

if __name__ == '__main__':
    main_guard(ElasticClient)
