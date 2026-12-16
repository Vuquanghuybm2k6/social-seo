from apps.discourse_base import DiscourseClient

class ObsidianClient(DiscourseClient):
    app_name = 'obsidian'
    base_url = 'https://forum.obsidian.md'

__all__ = ['ObsidianClient']
