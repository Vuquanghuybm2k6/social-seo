from apps.discourse_base import DiscourseClient

class LogseqClient(DiscourseClient):
    app_name = 'logseq'
    base_url = 'https://discuss.logseq.com'

__all__ = ['LogseqClient']
