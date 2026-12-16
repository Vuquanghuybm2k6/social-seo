"""VN-Zoom (vn-z.vn) XenForo 2 client."""

from apps.xenforo_base import XenForoClient


class VnZoomClient(XenForoClient):
    """Client for https://vn-z.vn."""

    app_name = "vnzoom"
    base_url = "https://vn-z.vn"
