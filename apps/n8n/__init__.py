"""n8n Community (community.n8n.io) app package."""
from apps.discourse_base import DiscourseClient

class N8nClient(DiscourseClient):
    app_name = "n8n"
    base_url = "https://community.n8n.io"

__all__ = ["N8nClient"]
