from apps.discourse_base import DiscourseClient

class JuliaLangClient(DiscourseClient):
    app_name = 'julia_lang'
    base_url = 'https://discourse.julialang.org'

__all__ = ['JuliaLangClient']
