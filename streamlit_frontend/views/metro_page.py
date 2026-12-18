"""Hyderabad Metro Rail Planner page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client
from api_client import ApiError
from components.map_view import render_route_map


def render_metro_page() -> None:
    st.subheader("Hyderabad Metro Rail Journey Planner")
    st.caption(
        "Complete Red, Blue, and Green Line station dataset with interchange guidance, fare estimates, and operating hours."
    )

    try:
        data = api_client.get_metro_network()
    except ApiError as err:
        st.error(err.message)
        return

    stations = data.get("stations") or []
    op_ref = data.get("operating_reference") or {}

    c1, c2, c3 = st.columns(3)
    c1.info(f"**First / Last Train (Ref):**\n{op_ref.get('first_train', '~06:00 AM')} to {op_ref.get('last_train', '~11:00 PM')}")
    c2.info(f"**Operating Days:**\n{op_ref.get('operating_days', 'Daily (Mon–Sun)')}")
    c3.warning("**Live Status Notice:**\nCurated station & fare-slab estimates. Live train arrival times are unavailable.")

    filter_q = st.text_input("Search Metro Stations (by name, code, or line)", placeholder="e.g., ESI, Raidurg, Blue Line")
    filtered = [
        s
        for s in stations
        if not filter_q.strip()
        or filter_q.strip().lower() in s["name"].lower()
        or filter_q.strip().lower() in s["code"].lower()
        or filter_q.strip().lower() in s["line_name"].lower()
    ]

    if not filtered:
        st.warning("No Metro stations match your search filter.")
        return

    station_labels = [f"{s['name']} ({s['line_name']} · {s['code']})" for s in filtered]
    station_names = [s["name"] for s in filtered]

    col_a, col_b, col_btn = st.columns([2, 2, 1])
    default_from = station_names.index("Miyapur") if "Miyapur" in station_names else 0
    default_to = station_names.index("HITEC City") if "HITEC City" in station_names else min(1, len(station_names) - 1)

    from_idx = col_a.selectbox("Starting Station", range(len(filtered)), index=default_from, format_func=lambda i: station_labels[i])
    to_idx = col_b.selectbox("Destination Station", range(len(filtered)), index=default_to, format_func=lambda i: station_labels[i])

    plan_clicked = col_btn.button("Find Metro Route", type="primary", use_container_width=True)
    if plan_clicked or "metro_plan_result" not in st.session_state:
        try:
            with st.spinner("Computing Hyderabad Metro path..."):
                st.session_state["metro_plan_result"] = api_client.plan_metro_route(
                    filtered[from_idx]["name"], filtered[to_idx]["name"]
                )
        except ApiError as err:
            st.error(err.message)
            st.session_state["metro_plan_result"] = None

    plan = st.session_state.get("metro_plan_result")
    col_info, col_map = st.columns([1, 1.2], gap="large")

    with col_info:
        if plan:
            st.markdown(f"#### {plan['route_title']}")
            st.caption(plan["route_subtitle"])
            m1, m2, m3 = st.columns(3)
            m1.metric("Est. Fare", f"₹{plan['estimated_cost_inr']:.0f}")
            m2.metric("Est. Time", f"~{plan['estimated_duration_min']} min")
            m3.metric("Interchanges", plan["transfers"])

            for idx, step in enumerate(plan.get("instructions") or [], start=1):
                st.write(f"{idx}. {step}")

            st_list = (plan.get("metro_details") or {}).get("stations") or []
            if st_list:
                st.markdown("**Station Sequence**")
                st.dataframe(pd.DataFrame(st_list)[["code", "name", "line_name", "is_interchange"]], use_container_width=True, hide_index=True)

    with col_map:
        waypoints = (plan or {}).get("waypoints") or [
            {
                "name": s["name"],
                "lat": s["latitude"],
                "lng": s["longitude"],
                "kind": "interchange" if s["is_interchange"] else "metro",
                "line_color": s["line_color"],
            }
            for s in stations
        ]
        render_route_map(
            geometry=(plan or {}).get("route_geometry") or [],
            waypoints=waypoints,
            transport_type="metro",
            height=460,
            key="metro_page_map",
        )
