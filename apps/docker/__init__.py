from apps.discourse_base import DiscourseClient

class DockerClient(DiscourseClient):
    app_name = 'docker'
    base_url = 'https://forums.docker.com'

__all__ = ['DockerClient']
