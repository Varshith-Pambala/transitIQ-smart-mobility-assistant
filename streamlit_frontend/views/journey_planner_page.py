"""Multi-Transport Journey Planner & Route Comparison page."""

from __future__ import annotations

import streamlit as st

import api_client
from api_client import ApiError
from components.location_picker import render_location_selector
from components.map_view import render_route_map
from i18n_helper import t


def render_journey_planner_page() -> None:
    st.subheader(t("planner.title"))
    st.caption(
        "Compare Hyderabad Metro, curated TSRTC/APSRTC buses, Combined Metro+Bus, and Personal Bike routes across global or local locations."
    )

    try:
        curated_locs = api_client.list_locations()
    except ApiError:
        curated_locs = []

    col_src, col_dst = st.columns(2, gap="large")
    with col_src:
        src_place = render_location_selector(
            label=t("common.source"),
            state_key="planner_source",
            curated_locations=curated_locs,
            default_place={
                "name": "Kukatpally",
                "city": "Hyderabad",
                "state": "Telangana",
                "latitude": 17.4849,
                "longitude": 78.4138,
            },
            pick_target_name="source",
        )
    with col_dst:
        dst_place = render_location_selector(
            label=t("common.destination"),
            state_key="planner_dest",
            curated_locations=curated_locs,
            default_place={
                "name": "HITEC City",
                "city": "Hyderabad",
                "state": "Telangana",
                "latitude": 17.4435,
                "longitude": 78.3772,
            },
            pick_target_name="destination",
        )

    c_swap, c_sort, c_mile, c_riders, c_petrol = st.columns([0.8, 1.2, 1, 1, 1.2])
    if c_swap.button("Swap A ↔ B", use_container_width=True):
        st.session_state["planner_source"], st.session_state["planner_dest"] = dst_place, src_place
        st.rerun()

    sort_by = c_sort.selectbox(
        t("planner.sortBy"),
        ["fastest", "cheapest", "shortest", "transfers"],
        format_func=lambda k: {
            "fastest": t("planner.sortFastest"),
            "cheapest": t("planner.sortCheapest"),
            "shortest": t("planner.sortShortest"),
            "transfers": t("planner.sortTransfers"),
        }[k],
    )

    user_prefs = (st.session_state.get("current_user") or {}).get("preferences") or {}
    mileage = c_mile.number_input(
        "Bike Mileage (km/L)",
        min_value=5.0,
        max_value=150.0,
        value=float(user_prefs.get("default_mileage_kmpl") or 40.0),
        step=0.5,
    )
    rider_count = c_riders.selectbox("Riders (Max 2)", [1, 2], index=0)

    # Resolve default city petrol price automatically
    city_for_petrol = src_place.get("city") or src_place.get("name") or "Hyderabad"
    if st.session_state.get("planner_petrol_city") != city_for_petrol:
        try:
            pinfo = api_client.get_petrol_by_city(city_for_petrol, src_place.get("state") or "")
            st.session_state["planner_petrol_price"] = float(pinfo["price_per_litre"])
            st.session_state["planner_petrol_label"] = pinfo["freshness_label"]
            st.session_state["planner_petrol_city"] = city_for_petrol
        except ApiError:
            st.session_state.setdefault("planner_petrol_price", 107.41)
            st.session_state.setdefault("planner_petrol_label", "Configurable fallback")

    petrol_price = c_petrol.number_input(
        f"Petrol ₹/L ({city_for_petrol})",
        min_value=10.0,
        max_value=300.0,
        value=float(st.session_state.get("planner_petrol_price", 107.41)),
        step=0.1,
    )

    selected_modes = st.multiselect(
        "Transport Modes to Compare",
        ["metro", "bus", "bike", "combined"],
        default=["metro", "bus", "bike", "combined"],
        format_func=lambda m: t(f"transport.{m}"),
    )

    trigger_search = st.button(t("landing.searchNow"), type="primary", use_container_width=True)
    if st.session_state.pop("planner_autosearch", False):
        trigger_search = True

    if trigger_search:
        if not src_place.get("name") or not dst_place.get("name"):
            st.warning("Please enter or select both starting location and destination.")
        else:
            try:
                with st.spinner("Calculating Metro, Bus & Bike routes..."):
                    res = api_client.search_journeys(
                        {
                            "source": src_place["name"],
                            "destination": dst_place["name"],
                            "source_lat": src_place.get("latitude"),
                            "source_lng": src_place.get("longitude"),
                            "source_city": src_place.get("city") or "",
                            "source_state": src_place.get("state") or "",
                            "dest_lat": dst_place.get("latitude"),
                            "dest_lng": dst_place.get("longitude"),
                            "dest_city": dst_place.get("city") or "",
                            "dest_state": dst_place.get("state") or "",
                            "preferred_modes": selected_modes or ["metro", "bus", "bike", "combined"],
                            "mileage_kmpl": mileage,
                            "rider_count": rider_count,
                            "petrol_price_per_litre": petrol_price,
                            "petrol_source_label": st.session_state.get("planner_petrol_label"),
                            "bike_model_name": user_prefs.get("preferred_bike_model") or "Personal Bike",
                        }
                    )
                st.session_state["planner_results"] = res
                st.session_state["planner_active_idx"] = 0
                if res.get("source"):
                    st.session_state["planner_source"] = res["source"]
                if res.get("destination"):
                    st.session_state["planner_dest"] = res["destination"]
            except ApiError as err:
                st.error(err.message)

    results = st.session_state.get("planner_results")
    options = list((results or {}).get("options") or [])
    if sort_by == "fastest":
        options.sort(key=lambda o: o["estimated_duration_min"])
    elif sort_by == "cheapest":
        options.sort(key=lambda o: o["estimated_cost_inr"])
    elif sort_by == "shortest":
        options.sort(key=lambda o: o["distance_km"])
    elif sort_by == "transfers":
        options.sort(key=lambda o: o["transfers"])

    col_cards, col_map = st.columns([1.05, 1.15], gap="large")

    with col_cards:
        if not options:
            st.info("Click **Compare Routes** or select points on the map to view available Metro, Bus, Combined, and Bike options.")
        else:
            active_idx = min(st.session_state.get("planner_active_idx", 0), len(options) - 1)
            for idx, opt in enumerate(options):
                is_selected = idx == active_idx
                with st.container(border=True):
                    top_l, top_r = st.columns([3, 1])
                    top_l.markdown(f"### {'✅ ' if is_selected else ''}{opt['route_title']}")
                    top_l.caption(f"{opt['route_subtitle']} · *{t('common.estimateBadge')}*")
                    top_r.metric(t("common.cost"), f"₹{opt['estimated_cost_inr']:.2f}")

                    k1, k2, k3 = st.columns(3)
                    k1.write(f"**{t('common.distance')}:** {opt['distance_km']} km")
                    k2.write(f"**{t('common.duration')}:** ~{opt['estimated_duration_min']} min")
                    k3.write(
                        f"**{t('common.transfers')}:** {t('common.direct') if opt['transfers'] == 0 else opt['transfers']}"
                    )

                    if opt.get("distance_note"):
                        st.caption(opt["distance_note"])

                    with st.expander(t("planner.instructions"), expanded=is_selected):
                        for step in opt.get("instructions") or []:
                            st.write(f"- {step}")

                    b1, b2, b3, b4 = st.columns(4)
                    if b1.button("View Map", key=f"map_opt_{idx}", use_container_width=True):
                        st.session_state["planner_active_idx"] = idx
                        st.rerun()
                    if b2.button("Save History", key=f"save_hist_{idx}", use_container_width=True):
                        if not st.session_state.get("auth_token"):
                            st.warning(t("common.loginRequired"))
                        else:
                            try:
                                api_client.search_journeys(
                                    {
                                        "source": results["source"]["name"],
                                        "destination": results["destination"]["name"],
                                        "source_lat": results["source"]["latitude"],
                                        "source_lng": results["source"]["longitude"],
                                        "dest_lat": results["destination"]["latitude"],
                                        "dest_lng": results["destination"]["longitude"],
                                        "preferred_modes": [opt["transport_type"]],
                                        "mileage_kmpl": mileage,
                                        "rider_count": rider_count,
                                        "petrol_price_per_litre": petrol_price,
                                        "save_selected_mode": opt["transport_type"],
                                    }
                                )
                                st.success("Saved to Travel History.")
                            except ApiError as err:
                                st.error(err.message)
                    if b3.button("Log Expense", key=f"log_exp_{idx}", use_container_width=True):
                        if not st.session_state.get("auth_token"):
                            st.warning(t("common.loginRequired"))
                        else:
                            mode_val = "metro" if opt["transport_type"] == "combined" else opt["transport_type"]
                            try:
                                api_client.create_expense(
                                    {
                                        "transport_type": mode_val,
                                        "amount_inr": opt["estimated_cost_inr"],
                                        "source": results["source"]["name"],
                                        "destination": results["destination"]["name"],
                                        "distance_km": opt["distance_km"],
                                        "notes": opt["route_title"],
                                    }
                                )
                                st.success(f"Logged ₹{opt['estimated_cost_inr']:.2f} expense.")
                            except ApiError as err:
                                st.error(err.message)
                    if b4.button("Favourite", key=f"fav_opt_{idx}", use_container_width=True):
                        if not st.session_state.get("auth_token"):
                            st.warning(t("common.loginRequired"))
                        else:
                            try:
                                api_client.create_favourite(
                                    label=f"{results['source']['name']} to {results['destination']['name']}",
                                    source=results["source"]["name"],
                                    destination=results["destination"]["name"],
                                    preferred_transport=opt["transport_type"],
                                )
                                st.success("Added to Favourites.")
                            except ApiError as err:
                                st.error(err.message)

            if results.get("unavailable_notes"):
                with st.expander("Unavailable Mode Notes"):
                    for note in results["unavailable_notes"]:
                        st.write(f"- {note}")

    with col_map:
        st.markdown(f"#### {t('planner.mapTitle')}")
        active_opt = options[min(st.session_state.get("planner_active_idx", 0), len(options) - 1)] if options else None

        tc1, tc2 = st.columns(2)
        show_traffic = tc1.checkbox("Show Traffic Overlay", value=False, key="planner_show_traffic")
        traffic_filter = (
            tc2.selectbox(
                "Traffic Filter",
                ["all", "low", "heavy"],
                format_func=lambda v: {
                    "all": "All Traffic Segments",
                    "low": "Show Low-Traffic Roads",
                    "heavy": "Show Heavy-Traffic Roads",
                }[v],
                key="planner_traffic_filter",
            )
            if show_traffic
            else "all"
        )

        pick_target = st.session_state.get("map_pick_target")
        if pick_target:
            st.info(f"Click anywhere on the map below to set your **{pick_target.title()}** location.")

        clicked = render_route_map(
            geometry=(active_opt or {}).get("route_geometry"),
            waypoints=(active_opt or {}).get("waypoints"),
            start_marker=src_place if src_place.get("latitude") is not None else None,
            end_marker=dst_place if dst_place.get("latitude") is not None else None,
            transport_type=(active_opt or {}).get("transport_type", "bike"),
            traffic=(active_opt or {}).get("traffic"),
            show_traffic=show_traffic,
            traffic_filter=traffic_filter,
            height=480,
            key="journey_planner_map",
        )

        if clicked and pick_target:
            lat, lng = clicked
            try:
                with st.spinner("Resolving clicked map location..."):
                    rev = api_client.geocode_reverse(lat, lng)
                resolved = {
                    "name": rev["name"],
                    "display_name": rev.get("display_name", rev["name"]),
                    "city": rev.get("city", ""),
                    "state": rev.get("state", ""),
                    "country": rev.get("country", ""),
                    "latitude": rev["latitude"],
                    "longitude": rev["longitude"],
                    "source": "map_click",
                }
                if pick_target == "source":
                    st.session_state["planner_source"] = resolved
                else:
                    st.session_state["planner_dest"] = resolved
                st.session_state["map_pick_target"] = None
                st.rerun()
            except ApiError as err:
                st.error(err.message)

        if show_traffic:
            st.caption(
                "Traffic Legend: 🟢 Low · 🟠 Moderate · 🔴 Heavy · ⚫ Unavailable. "
                + (
                    (active_opt or {}).get("traffic", {}).get("explanation")
                    or "OSRM routing alone does not provide live traffic conditions unless MAPBOX_ACCESS_TOKEN is configured on the backend."
                )
            )
        st.caption(t("planner.estimateDisclaimer"))
