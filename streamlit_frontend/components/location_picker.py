"""3-method location picker for Streamlit: Global Search, Curated Hub / Coordinates, and Map Click."""

from __future__ import annotations

from typing import Any, Dict, List
import streamlit as st

import api_client
from api_client import ApiError


def render_location_selector(
    label: str,
    state_key: str,
    curated_locations: List[Dict[str, Any]],
    default_place: Dict[str, Any],
    allow_map_pick_button: bool = True,
    pick_target_name: str = "source",
) -> Dict[str, Any]:
    """
    Render a clean 3-method location input widget backed by session_state:
    1) Curated hub quick select OR global OpenStreetMap Nominatim/Photon search
    2) Manual Latitude/Longitude coordinates entry
    3) 'Select on Map' mode toggle (handled by parent map via reverse geocoding)
    """
    if state_key not in st.session_state:
        st.session_state[state_key] = dict(default_place)

    current = st.session_state[state_key]
    st.markdown(f"**{label}**")

    if current.get("name"):
        coord_text = (
            f" ({current['latitude']:.4f}, {current['longitude']:.4f})"
            if current.get("latitude") is not None and current.get("longitude") is not None
            else ""
        )
        st.caption(f"Selected: **{current['name']}**{coord_text}")

    tab_search, tab_hub, tab_coords = st.tabs(["Search Worldwide", "Quick Hub", "GPS / Coords"])

    with tab_search:
        c_in, c_btn = st.columns([3, 1])
        query = c_in.text_input(
            "Search any city, area, street, or landmark",
            key=f"{state_key}_query",
            placeholder="e.g., HITEC City, Warangal, Eiffel Tower...",
            label_visibility="collapsed",
        )
        if c_btn.button("Search", key=f"{state_key}_search_btn", use_container_width=True):
            if len(query.strip()) < 2:
                st.warning("Type at least 2 characters to search.")
            else:
                try:
                    with st.spinner("Searching OpenStreetMap..."):
                        res = api_client.geocode_search(query.strip(), limit=8)
                    st.session_state[f"{state_key}_results"] = res.get("results", [])
                    if res.get("warning"):
                        st.info(res["warning"])
                except ApiError as err:
                    st.error(err.message)

        results = st.session_state.get(f"{state_key}_results") or []
        if results:
            labels = [f"{r['name']} — {r.get('display_name', '')[:70]}" for r in results]
            chosen_idx = st.selectbox(
                "Select search match",
                options=range(len(results)),
                format_func=lambda idx: labels[idx],
                key=f"{state_key}_pick_idx",
            )
            if st.button("Use Selected Place", key=f"{state_key}_apply_search"):
                chosen = results[chosen_idx]
                st.session_state[state_key] = {
                    "name": chosen["name"],
                    "display_name": chosen.get("display_name", chosen["name"]),
                    "city": chosen.get("city", ""),
                    "state": chosen.get("state", ""),
                    "country": chosen.get("country", ""),
                    "latitude": chosen["latitude"],
                    "longitude": chosen["longitude"],
                    "source": chosen.get("source", "nominatim"),
                }
                st.session_state.pop(f"{state_key}_results", None)
                st.rerun()

    with tab_hub:
        if curated_locations:
            names = [f"{loc['name']} ({loc['city']}, {loc['state']})" for loc in curated_locations]
            default_idx = 0
            for idx, loc in enumerate(curated_locations):
                if loc["name"].lower() == str(current.get("name", "")).lower():
                    default_idx = idx
                    break
            hub_idx = st.selectbox(
                "Verified Telangana / AP hubs",
                options=range(len(curated_locations)),
                index=default_idx,
                format_func=lambda i: names[i],
                key=f"{state_key}_hub_select",
                label_visibility="collapsed",
            )
            if st.button("Set Hub", key=f"{state_key}_set_hub"):
                loc = curated_locations[hub_idx]
                st.session_state[state_key] = {
                    "name": loc["name"],
                    "display_name": f"{loc['name']}, {loc['city']}, {loc['state']}",
                    "city": loc["city"],
                    "state": loc["state"],
                    "country": "India",
                    "latitude": loc["latitude"],
                    "longitude": loc["longitude"],
                    "source": "local_transit_hub",
                }
                st.rerun()

    with tab_coords:
        col_lat, col_lng = st.columns(2)
        lat_val = col_lat.number_input(
            "Latitude",
            min_value=-90.0,
            max_value=90.0,
            value=float(current.get("latitude") or 17.4375),
            format="%.5f",
            key=f"{state_key}_lat_in",
        )
        lng_val = col_lng.number_input(
            "Longitude",
            min_value=-180.0,
            max_value=180.0,
            value=float(current.get("longitude") or 78.4483),
            format="%.5f",
            key=f"{state_key}_lng_in",
        )
        if st.button("Reverse-Geocode Coordinates", key=f"{state_key}_rev_btn"):
            try:
                with st.spinner("Resolving coordinates..."):
                    rev = api_client.geocode_reverse(lat_val, lng_val)
                st.session_state[state_key] = {
                    "name": rev["name"],
                    "display_name": rev.get("display_name", rev["name"]),
                    "city": rev.get("city", ""),
                    "state": rev.get("state", ""),
                    "country": rev.get("country", ""),
                    "latitude": rev["latitude"],
                    "longitude": rev["longitude"],
                    "source": "coordinates",
                }
                st.rerun()
            except ApiError as err:
                st.error(err.message)

    col_act1, col_act2 = st.columns(2)
    if allow_map_pick_button:
        is_active = st.session_state.get("map_pick_target") == pick_target_name
        btn_label = "Picking on Map..." if is_active else f"Select {pick_target_name.title()} on Map"
        if col_act1.button(
            btn_label,
            key=f"{state_key}_mappick",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state["map_pick_target"] = None if is_active else pick_target_name
            st.rerun()

    if col_act2.button("Clear", key=f"{state_key}_clear", use_container_width=True):
        st.session_state[state_key] = {
            "name": "",
            "city": "",
            "state": "",
            "latitude": None,
            "longitude": None,
        }
        st.rerun()

    return st.session_state[state_key]
