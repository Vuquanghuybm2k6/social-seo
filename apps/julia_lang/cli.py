from apps.cli_base import main_guard
from apps.julia_lang import JuliaLangClient

if __name__ == '__main__':
    main_guard(JuliaLangClient)
