"""Home / Landing Page preserving TransitIQ branding, Hyderabad hero visual, and quick route search."""

from __future__ import annotations

from pathlib import Path
import streamlit as st

import api_client
from i18n_helper import t

HERO_IMG_PATH = Path(__file__).resolve().parent.parent / "assets" / "hyderabad-hero.jpg"


def render_home_page() -> None:
    col_left, col_right = st.columns([1.15, 1], gap="large")

    with col_left:
        st.markdown(
            """
            <div style="background:#123B32;color:#FFFFFF;padding:28px;border-radius:18px;">
              <span style="display:inline-block;background:rgba(255,255,255,0.12);color:#A3D977;padding:5px 12px;border-radius:999px;font-size:12px;font-weight:700;">
                One Platform. Smarter Journeys.
              </span>
              <h1 style="margin:14px 0 4px 0;font-size:38px;color:#FFFFFF;">TransitIQ</h1>
              <p style="margin:0 0 12px 0;color:#A3D977;font-size:17px;font-weight:600;">
                Smart Mobility &amp; Journey Assistant
              </p>
              <p style="margin:0;color:#D9EFE7;font-size:14px;line-height:1.6;">
                Plan multi-modal commutes across Hyderabad, Telangana &amp; Andhra Pradesh—or search places worldwide—compare Metro, TSRTC Bus, and Personal Bike fuel costs, and control your daily travel budget.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.write("")
        b1, b2, b3 = st.columns(3)
        if b1.button("Plan Your Journey", type="primary", use_container_width=True):
            st.session_state["active_page"] = "Journey Planner"
            st.rerun()
        if b2.button("Hyderabad Metro", use_container_width=True):
            st.session_state["active_page"] = "Hyderabad Metro"
            st.rerun()
        if b3.button("Bike & Petrol", use_container_width=True):
            st.session_state["active_page"] = "Bike & Petrol"
            st.rerun()

    with col_right:
        if HERO_IMG_PATH.exists():
            st.image(
                str(HERO_IMG_PATH),
                caption="Hyderabad Multi-Modal Corridor: Metro Rail · TSRTC Bus · Helmeted Rider",
                use_container_width=True,
            )

        try:
            locs = api_client.list_locations()
        except Exception:
            locs = []

        loc_names = [loc["name"] for loc in locs] if locs else ["Kukatpally", "HITEC City", "Miyapur", "Secunderabad", "LB Nagar", "Gachibowli"]
        with st.form("landing_quick_search"):
            st.markdown(f"**{t('dashboard.quickSearch')}**")
            c1, c2 = st.columns(2)
            src_idx = loc_names.index("Kukatpally") if "Kukatpally" in loc_names else 0
            dst_idx = loc_names.index("HITEC City") if "HITEC City" in loc_names else min(1, len(loc_names) - 1)
            quick_src = c1.selectbox(t("common.source"), loc_names, index=src_idx)
            quick_dst = c2.selectbox(t("common.destination"), loc_names, index=dst_idx)
            if st.form_submit_button(t("landing.searchNow"), type="primary", use_container_width=True):
                src_obj = next((l for l in locs if l["name"] == quick_src), {"name": quick_src})
                dst_obj = next((l for l in locs if l["name"] == quick_dst), {"name": quick_dst})
                st.session_state["planner_source"] = src_obj
                st.session_state["planner_dest"] = dst_obj
                st.session_state["planner_autosearch"] = True
                st.session_state["active_page"] = "Journey Planner"
                st.rerun()

    st.divider()
    st.subheader(t("landing.featuresTitle"))
    c_m, c_b, c_k = st.columns(3)
    with c_m:
        st.markdown("#### 🚇 Hyderabad Metro Rail")
        st.write(
            "Complete Red, Blue, and Green Line station routing across 60 station records with Ameerpet, Parade Ground, and MGBS interchanges and fare estimates."
        )
    with c_b:
        st.markdown("#### 🚌 TSRTC & RTC Bus")
        st.write(
            "Curated TSRTC & APSRTC bus routes (`10K`, `218D`, `127K`, `113M`, `Pushpak`) with stop markers, 1-transfer routing, and fare estimates."
        )
    with c_k:
        st.markdown("#### 🏍️ Personal Bike & Petrol")
        st.write(
            "OSRM road-distance routing with alternative routes, city-based petrol defaults, custom bike mileage, and one-way / round-trip fuel costs."
        )

    st.divider()
    col_cov, col_sample = st.columns([1.2, 1])
    with col_cov:
        st.subheader(t("landing.coverageTitle"))
        st.write(
            "Built for Hyderabad & Telangana/AP hubs (Kukatpally, Miyapur, Ameerpet, SR Nagar, HITEC City, Gachibowli, Secunderabad, LB Nagar, Warangal, Vijayawada, Visakhapatnam, Tirupati) plus global OpenStreetMap search."
        )
        st.markdown(
            "- Global OpenStreetMap Nominatim + Photon Search\n"
            "- English, తెలుగు (Telugu) & हिन्दी (Hindi) Regional Language Assistant\n"
            "- Daily & Monthly Travel Budget Manager with Expense Analytics"
        )
    with col_sample:
        st.info(
            "**Sample Bike Petrol Calculation** *(40 km/L editable baseline, ₹110/L)*\n\n"
            "- Road Distance: **20 km**\n"
            "- Fuel Required (`20 / 40`): **0.50 Litres**\n"
            "- Estimated Petrol Cost: **₹55.00**"
        )
