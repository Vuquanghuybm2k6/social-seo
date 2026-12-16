from apps.discourse_base import DiscourseClient

class IntervalsClient(DiscourseClient):
    app_name = 'intervals'
    base_url = 'https://forum.intervals.icu'

__all__ = ['IntervalsClient']
