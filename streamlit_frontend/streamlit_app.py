"""TransitIQ – Smart Mobility & Journey Assistant (Streamlit Community Cloud Entry Point)."""

from __future__ import annotations

import streamlit as st

import api_client
from api_client import ApiError
from components.auth_ui import render_auth_page, sync_authenticated_user
from i18n_helper import LANGUAGE_LABELS, t
from views.bike_petrol_page import render_bike_petrol_page
from views.budget_page import render_budget_page
from views.dashboard_page import render_dashboard_page
from views.history_favourites_page import render_history_favourites_page
from views.home_page import render_home_page
from views.journey_planner_page import render_journey_planner_page
from views.metro_page import render_metro_page
from views.bus_page import render_bus_page
from views.profile_settings_page import render_profile_settings_page

st.set_page_config(
    page_title="TransitIQ – Smart Mobility & Journey Assistant",
    page_icon="🚇",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS preserving TransitIQ palette (#123B32 dark green, #24765A secondary, #A3D977 accent, #F6F8F6 bg)
st.markdown(
    """
    <style>
      .stApp { background-color: #F6F8F6; color: #17221E; }
      [data-testid="stSidebar"] { background-color: #123B32; color: #FFFFFF; }
      [data-testid="stSidebar"] * { color: #F1F8F5 !important; }
      [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] * { color: #17221E !important; }
      [data-testid="stSidebar"] input { color: #17221E !important; }
      [data-testid="stSidebar"] button { background-color: #24765A !important; border-color: rgba(255,255,255,0.2) !important; }
      div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid rgba(18, 59, 50, 0.12);
        padding: 14px 16px;
        border-radius: 14px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

if "language" not in st.session_state:
    st.session_state["language"] = "en"
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Home"

sync_authenticated_user()

PAGES = [
    "Home",
    "Journey Planner",
    "Hyderabad Metro",
    "TSRTC Bus",
    "Bike & Petrol",
    "Dashboard",
    "Budget Manager",
    "History & Favourites",
    "Profile & Settings",
    "Login / Register",
]

with st.sidebar:
    st.markdown("## TransitIQ")
    st.caption("Smart Mobility & Journey Assistant")

    # Regional Language Assistant selector (English / Telugu / Hindi)
    lang_codes = ["en", "te", "hi"]
    selected_lang = st.selectbox(
        "Language / భాష / भाषा",
        options=lang_codes,
        index=lang_codes.index(st.session_state["language"]) if st.session_state["language"] in lang_codes else 0,
        format_func=lambda code: LANGUAGE_LABELS[code],
    )
    if selected_lang != st.session_state["language"]:
        st.session_state["language"] = selected_lang
        if st.session_state.get("auth_token"):
            try:
                api_client.update_language_preference(selected_lang)
            except ApiError:
                pass
        st.rerun()

    st.divider()

    cur_idx = PAGES.index(st.session_state["active_page"]) if st.session_state["active_page"] in PAGES else 0
    chosen_page = st.radio(
        "Navigation",
        options=PAGES,
        index=cur_idx,
        format_func=lambda p: {
            "Home": f"🏠 {t('nav.home')}",
            "Journey Planner": f"🧭 {t('nav.planner')}",
            "Hyderabad Metro": f"🚇 {t('transport.metro')}",
            "TSRTC Bus": f"🚌 {t('transport.bus')}",
            "Bike & Petrol": f"🏍️ {t('nav.bike')}",
            "Dashboard": f"📊 {t('nav.dashboard')}",
            "Budget Manager": f"💰 {t('nav.budget')}",
            "History & Favourites": f"🕘 {t('nav.history')} & {t('nav.favourites')}",
            "Profile & Settings": f"⚙️ {t('nav.profile')}",
            "Login / Register": f"🔐 {t('nav.login')} / {t('nav.register')}",
        }.get(p, p),
    )
    if chosen_page != st.session_state["active_page"]:
        st.session_state["active_page"] = chosen_page
        st.rerun()

    st.divider()
    if st.session_state.get("current_user"):
        u = st.session_state["current_user"]
        st.write(f"Signed in as **{u['full_name']}**")
        if st.button(t("nav.logout"), use_container_width=True):
            st.session_state.pop("auth_token", None)
            st.session_state.pop("current_user", None)
            st.session_state["active_page"] = "Home"
            st.rerun()
    else:
        st.caption("Guest Mode (sign in for Budget, History & Favourites)")

    with st.expander("Backend Connection"):
        st.caption(f"API: `{api_client.get_api_base_url()}`")
        if st.button("Check Backend Status", use_container_width=True):
            try:
                res = api_client.check_health()
                st.success(f"Connected ({res.get('status', 'ok')})")
            except ApiError as err:
                st.error(err.message)

# Page Router
page = st.session_state["active_page"]
if page == "Home":
    render_home_page()
elif page == "Journey Planner":
    render_journey_planner_page()
elif page == "Hyderabad Metro":
    render_metro_page()
elif page == "TSRTC Bus":
    render_bus_page()
elif page == "Bike & Petrol":
    render_bike_petrol_page()
elif page == "Dashboard":
    render_dashboard_page()
elif page == "Budget Manager":
    render_budget_page()
elif page == "History & Favourites":
    render_history_favourites_page()
elif page == "Profile & Settings":
    render_profile_settings_page()
elif page == "Login / Register":
    render_auth_page()
