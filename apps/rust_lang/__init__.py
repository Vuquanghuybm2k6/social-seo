from apps.discourse_base import DiscourseClient

class RustLangClient(DiscourseClient):
    app_name = 'rust_lang'
    base_url = 'https://users.rust-lang.org'

__all__ = ['RustLangClient']
