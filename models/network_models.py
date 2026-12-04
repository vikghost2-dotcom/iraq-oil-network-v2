from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Asset:
    id: str
    name: str
    asset_type: str  # Field | Refinery | Crossing
    region: str
    lat: float
    lon: float
    capacity_bpd: int
    status: str = "Active"
    is_illegal: bool = False

    @property
    def legal_status(self) -> str:
        """يعيد صفة المنشأة القانونية بناءً على حقل is_illegal."""
        return "Illegal" if self.is_illegal else "Official"


@dataclass
class SupplyRoute:
    id: str
    name: str
    origin_id: str
    destination_id: str
    route_type: str  # Official | Unofficial
    transport_mode: str  # Pipeline | Truck | River
    volume_bpd: int
    risk_level: str = "Low"  # Low | Medium | High
    waypoints: List[tuple] = field(default_factory=list)


class OilSupplyNetwork:
    def __init__(self):
        self.assets: List[Asset] = []
        self.routes: List[SupplyRoute] = []

    def add_asset(self, asset: Asset) -> None:
        self.assets.append(asset)

    def add_route(self, route: SupplyRoute) -> None:
        self.routes.append(route)

    def get_asset_by_id(self, asset_id: str) -> Optional[Asset]:
        for asset in self.assets:
            if asset.id == asset_id:
                return asset
        return None

    def get_illegal_assets(self) -> List[Asset]:
        """يعيد جميع المنشآت المصنفة كغير قانونية."""
        return [asset for asset in self.assets if asset.is_illegal]

    def get_total_capacity(self, assets: Optional[List[Asset]] = None) -> int:
        """يحسب مجموع السعات اليومية (BPD) لقائمة منشآت محددة أو لجميع المنشآت."""
        target_assets = assets if assets is not None else self.assets
        return sum(asset.capacity_bpd for asset in target_assets)

    def get_total_volume(self, routes: Optional[List[SupplyRoute]] = None) -> int:
        """يحسب مجموع التدفق اليومي (BPD) لقائمة مسارات محددة أو لجميع المسارات."""
        target_routes = routes if routes is not None else self.routes
        return sum(route.volume_bpd for route in target_routes)

    def get_high_risk_routes(self) -> List[SupplyRoute]:
        """يعيد المسارات ذات مستوى الخطورة المرتفع (High)."""
        return [route for route in self.routes if route.risk_level == "High"]

    def summarize_by_region(self) -> Dict[str, dict]:
        """يجمع عدد المنشآت وإجمالي السعة اليومية لكل منطقة أو محافظة."""
        summary: Dict[str, dict] = {}
        for asset in self.assets:
            if asset.region not in summary:
                summary[asset.region] = {
                    "asset_count": 0,
                    "illegal_count": 0,
                    "total_capacity_bpd": 0,
                }
            summary[asset.region]["asset_count"] += 1
            if asset.is_illegal:
                summary[asset.region]["illegal_count"] += 1
            summary[asset.region]["total_capacity_bpd"] += asset.capacity_bpd
        return summary

    def filter_assets(
        self,
        asset_types=None,
        statuses=None,
        include_illegal: Optional[bool] = None,
    ) -> List[Asset]:
        result = self.assets
        if asset_types:
            result = [a for a in result if a.asset_type in asset_types]
        if statuses:
            result = [a for a in result if a.status in statuses]
        if include_illegal is not None:
            result = [a for a in result if a.is_illegal == include_illegal]
        return result

    def filter_routes(self, route_types=None, risk_levels=None) -> List[SupplyRoute]:
        result = self.routes
        if route_types:
            result = [r for r in result if r.route_type in route_types]
        if risk_levels:
            result = [r for r in result if r.risk_level in risk_levels]
        return result