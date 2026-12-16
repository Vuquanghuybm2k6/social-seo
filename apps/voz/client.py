"""VOZ (voz.vn) XenForo 2.3 client."""

from apps.xenforo_base import XenForoClient


class VozClient(XenForoClient):
    """Client for https://voz.vn."""

    app_name = "voz"
    base_url = "https://voz.vn"
