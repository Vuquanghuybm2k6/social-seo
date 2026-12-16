from apps.cli_base import main_guard
from apps.rust_lang import RustLangClient

if __name__ == '__main__':
    main_guard(RustLangClient)
