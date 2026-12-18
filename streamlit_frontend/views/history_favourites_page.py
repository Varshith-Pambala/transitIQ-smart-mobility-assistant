"""Travel History & Favourite Journeys page."""

from __future__ import annotations

import streamlit as st

import api_client
from api_client import ApiError
from components.auth_ui import require_login_notice
from i18n_helper import t


def render_history_favourites_page() -> None:
    if not require_login_notice():
        return

    tab_hist, tab_fav = st.tabs([t("history.title"), t("nav.favourites")])

    with tab_hist:
        _render_history_tab()

    with tab_fav:
        _render_favourites_tab()


def _render_history_tab() -> None:
    c1, c2, c3 = st.columns(3)
    mode_filter = c1.selectbox(t("history.filterMode"), ["", "metro", "bus", "bike", "combined"], format_func=lambda m: t("history.allModes") if m == "" else t(f"transport.{m}"))
    use_dates = c2.checkbox("Filter by Date Range", value=False)
    start_d = c2.date_input("From Date") if use_dates else None
    end_d = c3.date_input("To Date") if use_dates else None

    try:
        items = api_client.list_history(
            transport_type=mode_filter or None,
            start_date=start_d.isoformat() if start_d else None,
            end_date=end_d.isoformat() if end_d else None,
        )
    except ApiError as err:
        st.error(err.message)
        return

    if not items:
        st.info(t("common.noData"))
        return

    for item in items:
        with st.container(border=True):
            col_a, col_b, col_c = st.columns([3, 1, 1])
            col_a.markdown(f"**{item['source']} → {item['destination']}**")
            extra = (
                f" · {item['bike_model_name']} ({item['mileage_used_kmpl']} km/L, {item['fuel_required_litres']} L)"
                if item.get("bike_model_name")
                else ""
            )
            col_a.caption(
                f"`{item['transport_type'].upper()}` · {item['distance_km']} km · ~{item['estimated_duration_min']} min · {item['journey_date']}{extra}"
            )
            col_b.metric("Cost", f"₹{item['estimated_cost_inr']:.2f}")
            if col_c.button("Re-plan", key=f"replan_h_{item['id']}", use_container_width=True):
                st.session_state["planner_source"] = {"name": item["source"]}
                st.session_state["planner_dest"] = {"name": item["destination"]}
                st.session_state["planner_autosearch"] = True
                st.session_state["active_page"] = "Journey Planner"
                st.rerun()
            if col_c.button("Delete", key=f"del_h_{item['id']}", use_container_width=True):
                try:
                    api_client.delete_history_item(item["id"])
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)


def _render_favourites_tab() -> None:
    col_add, col_list = st.columns([1, 1.8], gap="large")
    try:
        curated_locs = api_client.list_locations()
        loc_names = [loc["name"] for loc in curated_locs]
    except ApiError:
        loc_names = ["Kukatpally", "HITEC City", "Miyapur", "Secunderabad", "LB Nagar"]

    with col_add:
        with st.form("add_fav_form"):
            st.markdown("#### Save New Favourite Route")
            label = st.text_input("Route Label", placeholder="e.g., Daily Office Commute")
            src = st.selectbox(t("common.source"), loc_names, index=0) if loc_names else st.text_input(t("common.source"))
            dst = st.selectbox(t("common.destination"), loc_names, index=min(1, len(loc_names) - 1)) if loc_names else st.text_input(t("common.destination"))
            pref_mode = st.selectbox("Preferred Transport", ["metro", "bus", "bike", "combined"], format_func=lambda m: t(f"transport.{m}"))
            if st.form_submit_button(t("common.save"), type="primary", use_container_width=True):
                try:
                    api_client.create_favourite(label.strip(), src, dst, pref_mode)
                    st.success("Favourite saved!")
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)

    with col_list:
        try:
            favs = api_client.list_favourites()
        except ApiError as err:
            st.error(err.message)
            return

        if not favs:
            st.info(t("common.noData"))
        else:
            for fav in favs:
                with st.container(border=True):
                    ca, cb, cc = st.columns([2.5, 1, 0.8])
                    ca.markdown(f"**{fav.get('label') or fav['source']}**")
                    ca.caption(f"{fav['source']} → {fav['destination']} · `{fav['preferred_transport'].upper()}`")
                    if cb.button("Compare", key=f"cmp_fav_{fav['id']}", use_container_width=True):
                        st.session_state["planner_source"] = {"name": fav["source"]}
                        st.session_state["planner_dest"] = {"name": fav["destination"]}
                        st.session_state["planner_autosearch"] = True
                        st.session_state["active_page"] = "Journey Planner"
                        st.rerun()
                    if cc.button("Delete", key=f"del_fav_{fav['id']}", use_container_width=True):
                        try:
                            api_client.delete_favourite(fav["id"])
                            st.rerun()
                        except ApiError as err:
                            st.error(err.message)
