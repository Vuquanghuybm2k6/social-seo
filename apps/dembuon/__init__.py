"""DemBuon.vn (dembuon.vn) XenForo app package."""
from apps.xenforo_base import XenForoClient

class DemBuonClient(XenForoClient):
    app_name = "dembuon"
    base_url = "https://dembuon.vn"

__all__ = ["DemBuonClient"]
