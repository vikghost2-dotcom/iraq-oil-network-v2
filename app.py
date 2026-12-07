import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from data.seed_data import build_sample_network

st.set_page_config(
    page_title="Oil Infrastructure & Supply Chain Network Analyzer in Iraq",
    layout="wide",
)

st.title("Oil Infrastructure & Supply Chain Network Analyzer in Iraq")
st.caption("تحليل منشآت النفط ومسارات الإمداد الرسمية وغير الرسمية في العراق")

net = build_sample_network()

# الفلاتر من الشريط الجانبي
st.sidebar.header("فلاتر الشبكة")
selected_types = st.sidebar.multiselect(
    "نوع المنشأة",
    options=["Field", "Refinery", "Crossing"],
    default=["Field", "Refinery", "Crossing"],
)
selected_statuses = st.sidebar.multiselect(
    "حالة المنشأة",
    options=["Active", "Maintenance", "Alert"],
    default=["Active", "Maintenance", "Alert"],
)
legal_filter_option = st.sidebar.selectbox(
    "الصفة القانونية للمنشآت",
    options=["الكل", "رسمي فقط (Official)", "غير قانوني فقط (Illegal)"],
    index=0,
)
selected_routes = st.sidebar.multiselect(
    "نوع المسار",
    options=["Official", "Unofficial"],
    default=["Official", "Unofficial"],
)
selected_risks = st.sidebar.multiselect(
    "مستوى المخاطر",
    options=["Low", "Medium", "High"],
    default=["Low", "Medium", "High"],
)

if legal_filter_option == "رسمي فقط (Official)":
    include_illegal_flag = False
elif legal_filter_option == "غير قانوني فقط (Illegal)":
    include_illegal_flag = True
else:
    include_illegal_flag = None

filtered_assets = net.filter_assets(
    asset_types=selected_types,
    statuses=selected_statuses,
    include_illegal=include_illegal_flag,
)
filtered_routes = net.filter_routes(
    route_types=selected_routes,
    risk_levels=selected_risks,
)

illegal_assets_filtered = [a for a in filtered_assets if a.is_illegal]

# المؤشرات العلوية
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("عدد المنشآت", len(filtered_assets))
col2.metric("منشآت غير قانونية", len(illegal_assets_filtered))
col3.metric("عدد المسارات", len(filtered_routes))
col4.metric(
    "إجمالي التدفق على المسارات (BPD)",
    f"{net.get_total_volume(filtered_routes):,}",
)
col5.metric(
    "مسارات غير رسمية",
    sum(1 for r in filtered_routes if r.route_type == "Unofficial"),
)

# تنبيه واضح إذا كانت هناك منشآت غير قانونية ضمن النتائج الحالية
if illegal_assets_filtered:
    illegal_names = "، ".join(f"{a.name} ({a.region})" for a in illegal_assets_filtered)
    st.warning(f"تنبيه أمني/رقابي: تم رصد منشآت مصنفة كغير قانونية ضمن العرض الحالي: {illegal_names}")

# الخريطة
m = folium.Map(
    location=[33.2232, 43.6793],  # مركز العراق الجغرافي
    zoom_start=6,
    min_zoom=5,
    max_bounds=True,
    tiles="OpenStreetMap",
)

# ضبط حدود العرض لتشمل كامل العراق بدقة
m.fit_bounds([[29.06, 38.79], [37.38, 48.57]])

icon_colors = {
    "Field": "green",
    "Refinery": "blue",
    "Crossing": "orange",
}

for asset in filtered_assets:
    if asset.is_illegal:
        color = "red"
        icon_name = "exclamation-triangle"
        legal_text = "غير قانوني (Illegal)"
    else:
        color = "darkred" if asset.status == "Alert" else icon_colors.get(asset.asset_type, "gray")
        icon_name = "industry"
        legal_text = "رسمي (Official)"

    popup_html = (
        f"<div dir='rtl' style='font-family: sans-serif; min-width: 200px;'>"
        f"<b>{asset.name}</b> ({asset.id})<br>"
        f"النوع: {asset.asset_type}<br>"
        f"الصفة القانونية: <b>{legal_text}</b><br>"
        f"المحافظة: {asset.region}<br>"
        f"الطاقة: {asset.capacity_bpd:,} BPD<br>"
        f"الحالة: {asset.status}"
        f"</div>"
    )
    folium.Marker(
        location=[asset.lat, asset.lon],
        popup=folium.Popup(popup_html, max_width=270),
        tooltip=f"{asset.name} [{legal_text}]",
        icon=folium.Icon(color=color, icon=icon_name, prefix="fa"),
    ).add_to(m)

for route in filtered_routes:
    origin = net.get_asset_by_id(route.origin_id)
    dest = net.get_asset_by_id(route.destination_id)
    if not origin or not dest:
        continue

    coords = route.waypoints if route.waypoints else [(origin.lat, origin.lon), (dest.lat, dest.lon)]
    is_unofficial = route.route_type == "Unofficial"
    line_color = "#d62728" if is_unofficial else "#1f77b4"
    dash_pattern = "8, 6" if is_unofficial else None

    popup_route = (
        f"<div dir='rtl' style='font-family: sans-serif; min-width: 200px;'>"
        f"<b>{route.name}</b> ({route.id})<br>"
        f"النوع: {route.route_type} ({route.transport_mode})<br>"
        f"الكمية: {route.volume_bpd:,} BPD<br>"
        f"المخاطر: {route.risk_level}"
        f"</div>"
    )
    folium.PolyLine(
        locations=coords,
        color=line_color,
        weight=4 if not is_unofficial else 3,
        opacity=0.85,
        dash_array=dash_pattern,
        popup=folium.Popup(popup_route, max_width=270),
        tooltip=f"{route.name} ({route.route_type})",
    ).add_to(m)

st_folium(m, width=None, height=520)

# بطاقة تفاصيل المنشأة المختارة
st.divider()
st.subheader("فحص تفاصيل منشأة محددة")
if filtered_assets:
    asset_options = {f"{a.name} — {a.region} ({a.id})": a for a in filtered_assets}
    selected_label = st.selectbox("اختر منشأة لعرض تفاصيلها", options=list(asset_options.keys()))
    selected_asset = asset_options[selected_label]

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("النوع", selected_asset.asset_type)
    d2.metric("المحافظة / المنطقة", selected_asset.region)
    d3.metric("السعة اليومية (BPD)", f"{selected_asset.capacity_bpd:,}")
    d4.metric("الصفة القانونية", "غير قانوني" if selected_asset.is_illegal else "رسمي")

    st.caption(
        f"المعرف: `{selected_asset.id}` | الحالة: `{selected_asset.status}` | "
        f"الإحداثيات: `({selected_asset.lat}, {selected_asset.lon})`"
    )
else:
    st.info("لا توجد منشآت متاحة للفحص ضمن الفلاتر الحالية.")

# ملخص الشبكة حسب المحافظة / المنطقة
st.subheader("ملخص الشبكة حسب المحافظة / المنطقة")
region_summary = net.summarize_by_region()
if region_summary:
    summary_rows = [
        {
            "المحافظة / المنطقة": region,
            "عدد المنشآت": info["asset_count"],
            "منشآت غير قانونية": info["illegal_count"],
            "إجمالي السعة (BPD)": info["total_capacity_bpd"],
        }
        for region, info in region_summary.items()
    ]
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True)

# الجداول التفصيلية
st.subheader("جدول المنشآت")
if filtered_assets:
    assets_df = pd.DataFrame([
        {**a.__dict__, "legal_status": a.legal_status}
        for a in filtered_assets
    ])
    st.dataframe(assets_df, use_container_width=True)

    csv_assets = assets_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="تحميل جدول المنشآت (CSV)",
        data=csv_assets,
        file_name="iraq_oil_assets_filtered.csv",
        mime="text/csv",
    )
else:
    st.info("لا توجد منشآت مطابقة للفلاتر الحالية.")

st.subheader("جدول مسارات الإمداد")
if filtered_routes:
    st.dataframe(
        pd.DataFrame([{k: v for k, v in r.__dict__.items() if k != "waypoints"} for r in filtered_routes]),
        use_container_width=True,
    )
else:
    st.info("لا توجد مسارات مطابقة للفلاتر الحالية.")

st.divider()
st.subheader("فريق التطوير")

col_a, col_b, col_c, col_d = st.columns(4)

with col_a:
    st.write("حسين الأسدي")
    st.link_button("Telegram: @A_SDE", "https://t.me/A_SDE")

with col_b:
    st.write("علي حسن")
    st.link_button("Telegram: @E12_er", "https://t.me/E12_er")

with col_c:
    st.write("سيد فؤاد")
    st.link_button("Telegram: @F2004_u", "https://t.me/F2004_u")
    
with col_d:
    st.write("سجاد حيدر")
    st.link_button("Telegram: @kkggvip", "https://t.me/kkggvip")


    
