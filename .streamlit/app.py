import streamlit as st
import json
from datetime import datetime, timedelta, timezone

from fetchers import get_ff_events, translate_text, analyze_risk_clusters
from analysis import compute_surprise, compute_rate_gap, compute_inflation_gap, generate_scenario
from glossary import GLOSSARY
from graph3d import make_3d_surface

KABUL = timezone(timedelta(hours=4, minutes=30))

st.set_page_config(page_title="Forex Analysis", page_icon="📊", layout="wide")

# Load config
with open("config.json") as f:
    CFG = json.load(f)

now = datetime.now(KABUL)

# ── Sidebar ──
st.sidebar.title("⚙️ تنظیمات")
mode = st.sidebar.radio("ګراف ډول", ["3D", "2D"], index=0 if CFG["graph_mode"] == "3D" else 1)
alert_min = st.sidebar.slider("خبرتیا (دقیقې)", 15, 120, CFG["alert_minutes"])
show_translate = st.sidebar.checkbox("خودکار ژباړه", value=CFG["translate"])

# ── Header ──
col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    st.markdown(f"""
    <div style="border:2px solid #fbbf24;border-radius:12px;padding:8px 16px;text-align:center;">
        <span style="color:#fbbf24;font-size:24px;font-weight:bold;">+4:30</span><br>
        <span style="color:#E6EDF3;font-size:14px;">کابل وخت</span>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <h1 style="text-align:right;color:#E6EDF3;">فوریکس تحلیل</h1>
    <p style="text-align:right;color:#9ca3af;">د یورو او ډالر تحلیلي ډشبورډ</p>""", unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div style="text-align:left;padding-top:10px;">
        <span style="color:#22c55e;font-size:14px;">● ژوندی</span><br>
        <span style="color:#E6EDF3;font-size:16px;">{now.strftime('%H:%M')}</span>
    </div>""", unsafe_allow_html=True)

# ── Page Navigation ──
pages = {
    "📊 تحلیل": "analysis",
    "🧊 ګراف": "graph",
    "🗣️ ویناوې": "speeches",
    "📖 قاموس": "glossary",
}
page = st.segmented_control("صفحه", list(pages.keys()), default="📊 تحلیل")

# ─── PAGE: تحلیل ───
if page == "📊 تحلیل":
    events = get_ff_events()
    clusters = analyze_risk_clusters(events)

    # KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("CPI · USD", "3.7%", delta="F: 3.7%")
    with k2:
        st.metric("Core CPI · USD", "2.9%", delta="P: 2.6%", delta_color="inverse")
    with k3:
        st.metric("HICP · EUR", "3.7%", delta="Core 2.4%")
    with k4:
        gap = compute_rate_gap()
        st.metric("Rate Gap", f"+{gap}%", delta="Fed 4.25% / ECB 2.50%")

    st.divider()

    # Main content: Risk Clusters | 3D Graph | Analysis
    c1, c2, c3 = st.columns([1, 2, 1])

    with c1:
        st.subheader("د خطر کړکۍ")
        for cl in clusters:
            color = "#ef4444" if cl["level"] == "tr_luu_khatarnak" else "#f97316"
            label = "تر ټولو خطرناک" if cl["level"] == "tr_luu_khatarnak" else "لوړ خطر"
            st.markdown(f"""
            <div style="border-left:4px solid {color};padding:8px 12px;margin-bottom:8px;background:#161B22;border-radius:4px;">
                <span style="color:{color};font-weight:bold;">● {cl['time']}</span><br>
                <span style="color:#E6EDF3;font-size:14px;">{cl['events'][0][:30]} · {cl['count']} events</span><br>
                <span style="color:{color};font-size:12px;">{label}</span>
            </div>""", unsafe_allow_html=True)

        # Hawkish/Dovish meter placeholder
        st.markdown("""
        <div style="text-align:center;margin-top:20px;">
            <span style="color:#3b82f6;">◄</span>
            <span style="color:#E6EDF3;font-size:12px;"> Hawkish / Dovish </span>
            <span style="color:#ef4444;">►</span>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.subheader("")
        fig = make_3d_surface(mode)
        st.plotly_chart(fig, use_container_width=True)

    with c3:
        st.subheader("تحلیل")
        inf_gap = compute_inflation_gap()
        scenario = generate_scenario()
        st.metric("Surprise", "+0.2", delta_color="off")
        st.metric("Inflation Gap", str(inf_gap), delta_color="off")
        st.metric("Confluence", "4", delta_color="inverse")

        st.divider()
        st.markdown("### د CPI سناریو")
        for k, v in scenario.items():
            st.markdown(f"""
            <div style="padding:6px 10px;margin-bottom:4px;border-radius:4px;background:#161B22;">
                <span style="color:{v['color']};font-weight:bold;">{v['condition']}</span>
                <span style="color:#E6EDF3;"> → {v['direction']}</span>
            </div>""", unsafe_allow_html=True)

        # Countdown to next event
        upcoming = [e for e in events if e["state"] == "UPCOMING"]
        if upcoming:
            nxt = upcoming[0]
            diff = (nxt["datetime"] - now).total_seconds()
            h = int(diff // 3600)
            m = int((diff % 3600) // 60)
            s = int(diff % 60)
            st.markdown(f"""
            <div style="text-align:center;margin-top:20px;">
                <span style="color:#00d4ff;font-size:36px;font-family:monospace;">
                    {h:02d} : {m:02d} : {s:02d}
                </span><br>
                <span style="color:#9ca3af;font-size:12px;">تر {nxt['title'][:20]}</span>
            </div>""", unsafe_allow_html=True)

# ─── PAGE: ګراف ───
elif page == "🧊 ګراف":
    st.subheader("3D / 2D ګراف")
    fig = make_3d_surface(mode)
    st.plotly_chart(fig, use_container_width=True)

# ─── PAGE: ویناوې ───
elif page == "🗣️ ویناوې":
    st.subheader("د مرکزي بانک مشرانو ویناوې")
    speeches = [
        {"speaker": "Kevin Warsh (Fed Chair)", "date": "2026-12-09", "topic": "FOMC Press Conference"},
        {"speaker": "Christine Lagarde (ECB President)", "date": "2026-12-09", "topic": "ECB Monetary Policy"},
        {"speaker": "Hernández de Cos (ECB Designate)", "date": "2026-12-07", "topic": "European Parliament"},
    ]
    for sp in speeches:
        en_text = f"{sp['speaker']} spoke about {sp['topic']} on {sp['date']}."
        ps_text = translate_text(en_text) if show_translate else en_text
        st.markdown(f"""
        <div style="background:#161B22;padding:12px;border-radius:8px;margin-bottom:10px;">
            <span style="color:#00d4ff;font-weight:bold;">{sp['speaker']}</span><br>
            <span style="color:#9ca3af;font-size:12px;">{sp['date']} · {sp['topic']}</span><br>
            <span style="color:#E6EDF3;margin-top:6px;display:block;">{ps_text}</span>
        </div>""", unsafe_allow_html=True)

# ─── PAGE: قاموس ───
elif page == "📖 قاموس":
    st.subheader("د اصطلاحاتو قاموس")
    cols = st.columns(3)
    for i, (term, info) in enumerate(GLOSSARY.items()):
        with cols[i % 3]:
            st.markdown(f"""
            <div style="background:#161B22;padding:12px;border-radius:8px;margin-bottom:8px;">
                <span style="color:#00d4ff;font-weight:bold;font-size:16px;">{term}</span><br>
                <span style="color:#E6EDF3;font-size:14px;">{info['ps']}</span><br>
                <span style="color:#9ca3af;font-size:11px;">{info['desc_ps']}</span>
            </div>""", unsafe_allow_html=True)
