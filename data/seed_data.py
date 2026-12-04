from models.network_models import Asset, OilSupplyNetwork, SupplyRoute


def build_sample_network() -> OilSupplyNetwork:
    net = OilSupplyNetwork()

    assets = [
        Asset("F-01", "حقل الرميلة الشمالي", "Field", "البصرة", 30.568, 47.295, 1400000, "Active"),
        Asset("F-02", "حقل غرب القرنة 1", "Field", "البصرة", 30.862, 47.265, 600000, "Active"),
        Asset("F-03", "حقل كركوك", "Field", "كركوك", 35.468, 44.392, 380000, "Maintenance"),
        Asset("F-04", "حقل مجنون", "Field", "البصرة", 31.120, 47.620, 240000, "Active"),
        Asset("F-05", "حقل شرق بغداد", "Field", "بغداد", 33.360, 44.540, 95000, "Active"),
        Asset("R-01", "مصفى البصرة", "Refinery", "البصرة", 30.392, 47.825, 210000, "Active"),
        Asset("R-02", "مصفى بيجي", "Refinery", "صلاح الدين", 34.918, 43.541, 150000, "Active"),
        Asset("R-03", "مصفى الدورة", "Refinery", "بغداد", 33.266, 44.432, 110000, "Active"),
        Asset(
            "R-IL-01",
            "مصفى جرف الصخر (غير قانوني)",
            "Refinery",
            "بابل",
            32.833,
            44.145,
            35000,
            "Alert",
            is_illegal=True,
        ),
        Asset("C-01", "ميناء البصرة النفطي", "Crossing", "البصرة", 29.730, 48.810, 1800000, "Active"),
        Asset("C-02", "معبر إبراهيم الخليل", "Crossing", "دهوك", 37.145, 42.632, 250000, "Active"),
        Asset("C-03", "معبر حدودي فرعي", "Crossing", "السليمانية", 35.610, 45.920, 45000, "Alert"),
    ]
    for a in assets:
        net.add_asset(a)

    routes = [
        SupplyRoute(
            "RT-01", "خط التصدير الجنوبي الرئيسي", "F-01", "C-01",
            "Official", "Pipeline", 1250000, "Low",
            waypoints=[(30.568, 47.295), (30.150, 48.200), (29.730, 48.810)]
        ),
        SupplyRoute(
            "RT-02", "إمداد مصفى البصرة", "F-02", "R-01",
            "Official", "Pipeline", 210000, "Low",
            waypoints=[(30.862, 47.265), (30.620, 47.550), (30.392, 47.825)]
        ),
        SupplyRoute(
            "RT-03", "خط الشمال نحو إبراهيم الخليل", "F-03", "C-02",
            "Official", "Pipeline", 180000, "Medium",
            waypoints=[(35.468, 44.392), (36.300, 43.500), (37.145, 42.632)]
        ),
        SupplyRoute(
            "RT-04", "نقل صهاريج إلى مصفى الدورة", "F-04", "R-03",
            "Official", "Truck", 85000, "Medium",
            waypoints=[(31.120, 47.620), (32.150, 46.020), (33.266, 44.432)]
        ),
        SupplyRoute(
            "RT-05", "مسار صهاريج غير رسمي شرقي", "F-03", "C-03",
            "Unofficial", "Truck", 32000, "High",
            waypoints=[(35.468, 44.392), (35.540, 45.150), (35.610, 45.920)]
        ),
        SupplyRoute(
            "RT-06", "إمداد غير رسمي إلى جرف الصخر", "F-05", "R-IL-01",
            "Unofficial", "Truck", 28000, "High",
            waypoints=[(33.360, 44.540), (33.080, 44.320), (32.833, 44.145)]
        ),
    ]
    for r in routes:
        net.add_route(r)

    return net