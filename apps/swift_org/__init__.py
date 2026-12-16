from apps.discourse_base import DiscourseClient

class SwiftOrgClient(DiscourseClient):
    app_name = 'swift_org'
    base_url = 'https://forums.swift.org'

__all__ = ['SwiftOrgClient']
