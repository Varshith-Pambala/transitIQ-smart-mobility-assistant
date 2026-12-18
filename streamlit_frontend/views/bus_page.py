"""TSRTC & APSRTC Bus Planner page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client
from api_client import ApiError
from components.map_view import render_route_map


def render_bus_page() -> None:
    st.subheader("TSRTC & RTC Bus Journey Planner")
    st.caption(
        "Search Hyderabad, Telangana & Andhra Pradesh bus stops, find direct or 1-transfer curated routes, and inspect stop maps."
    )
    st.warning(
        "Curated Dataset Notice: Fares, durations, and corridor stops are curated TSRTC/APSRTC reference estimates. Live TSRTC GPS bus tracking is unavailable."
    )

    try:
        data = api_client.get_bus_network()
    except ApiError as err:
        st.error(err.message)
        return

    stops = data.get("stops") or []
    routes = data.get("routes") or []

    stop_filter = st.text_input("Search Bus Stops", placeholder="e.g., Secunderabad, Kukatpally, Gachibowli, Koti")
    filtered_stops = [
        s
        for s in stops
        if not stop_filter.strip()
        or stop_filter.strip().lower() in s["name"].lower()
        or stop_filter.strip().lower() in s["area"].lower()
        or stop_filter.strip().lower() in s["city"].lower()
    ]

    if not filtered_stops:
        st.warning("No bus stops match your search.")
        return

    stop_labels = [f"{s['name']} ({s['area']}, {s['city']})" for s in filtered_stops]
    stop_areas = [s["area"] for s in filtered_stops]

    c1, c2, c3 = st.columns([2, 2, 1])
    def_from = stop_areas.index("Secunderabad") if "Secunderabad" in stop_areas else 0
    def_to = stop_areas.index("Kukatpally") if "Kukatpally" in stop_areas else min(1, len(stop_areas) - 1)
    from_idx = c1.selectbox("Starting Bus Stop", range(len(filtered_stops)), index=def_from, format_func=lambda i: stop_labels[i])
    to_idx = c2.selectbox("Destination Bus Stop", range(len(filtered_stops)), index=def_to, format_func=lambda i: stop_labels[i])

    if c3.button("Find Bus Route", type="primary", use_container_width=True) or "bus_plan_result" not in st.session_state:
        try:
            with st.spinner("Searching curated TSRTC/APSRTC corridors..."):
                st.session_state["bus_plan_result"] = api_client.plan_bus_route(
                    filtered_stops[from_idx]["area"], filtered_stops[to_idx]["area"]
                )
        except ApiError as err:
            st.error(err.message)
            st.session_state["bus_plan_result"] = None

    plan = st.session_state.get("bus_plan_result")
    col_l, col_r = st.columns([1, 1.2], gap="large")

    with col_l:
        if plan:
            st.markdown(f"#### {plan['route_title']}")
            st.caption(plan["route_subtitle"])
            m1, m2, m3 = st.columns(3)
            m1.metric("Est. Fare", f"₹{plan['estimated_cost_inr']:.0f}")
            m2.metric("Est. Time", f"~{plan['estimated_duration_min']} min")
            m3.metric("Transfers", plan["transfers"])
            for idx, step in enumerate(plan.get("instructions") or [], start=1):
                st.write(f"{idx}. {step}")

        st.markdown(f"#### Curated Corridors ({len(routes)})")
        if routes:
            df_routes = pd.DataFrame(routes)[["route_code", "route_name", "distance_km", "estimated_duration_min", "estimated_fare_inr"]]
            df_routes.columns = ["Code", "Route", "Distance (km)", "Duration (min)", "Est. Fare (₹)"]
            st.dataframe(df_routes, use_container_width=True, hide_index=True)

    with col_r:
        waypoints = (plan or {}).get("waypoints") or [
            {"name": s["name"], "lat": s["latitude"], "lng": s["longitude"], "kind": "bus"} for s in stops
        ]
        render_route_map(
            geometry=(plan or {}).get("route_geometry") or [],
            waypoints=waypoints,
            transport_type="bus",
            height=460,
            key="bus_page_map",
        )
