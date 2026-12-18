"""Dedicated Bike Journey Planner, Petrol Expense Calculator & City Petrol Price Directory."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client
from api_client import ApiError
from components.location_picker import render_location_selector
from components.map_view import render_route_map
from i18n_helper import t


def render_bike_petrol_page() -> None:
    tab_bike, tab_petrol = st.tabs([t("bike.title"), t("nav.petrol")])

    with tab_bike:
        _render_bike_planner_tab()

    with tab_petrol:
        _render_petrol_directory_tab()


def _render_bike_planner_tab() -> None:
    st.caption(
        "Calculate road distance via OSRM, compare alternative routes, check one-way & round-trip fuel consumption, and use city-based petrol defaults."
    )

    try:
        bikes = api_client.list_bike_models()
        curated_locs = api_client.list_locations()
    except ApiError as err:
        st.error(err.message)
        bikes, curated_locs = [], []

    col_form, col_result = st.columns([1, 1.15], gap="large")

    with col_form:
        use_custom = st.checkbox("Enter Custom Bike Brand & Model", value=False)
        if use_custom:
            cb1, cb2 = st.columns(2)
            bike_brand = cb1.text_input("Brand", value="Custom")
            bike_model_name = cb2.text_input("Model Name", placeholder="e.g., Suzuki Access 125")
            default_mileage = 40.0
            default_fuel = "Petrol"
        else:
            bike_labels = [f"{b['brand']} — {b['model_name']} (~{b['approx_mileage_kmpl']} km/L)" for b in bikes]
            if bikes:
                b_idx = st.selectbox(t("bike.selectBike"), range(len(bikes)), format_func=lambda i: bike_labels[i])
                chosen_bike = bikes[b_idx]
                bike_brand = chosen_bike["brand"]
                bike_model_name = chosen_bike["model_name"]
                default_mileage = float(chosen_bike["approx_mileage_kmpl"])
                default_fuel = chosen_bike.get("fuel_type", "Petrol")
            else:
                bike_brand = "Hero"
                bike_model_name = "Hero Splendor Plus"
                default_mileage = 40.0
                default_fuel = "Petrol"

        c_fuel, c_riders, c_mile = st.columns(3)
        fuel_type = c_fuel.selectbox("Fuel Type", ["Petrol", "E20 Petrol", "Petrol Hybrid"], index=0)
        rider_count = c_riders.selectbox("Riders (Max 2)", [1, 2], index=0)
        mileage = c_mile.number_input(
            "Mileage (km/L)",
            min_value=5.0,
            max_value=150.0,
            value=default_mileage,
            step=0.5,
        )
        st.caption(t("bike.mileageHelper"))

        if use_custom and bike_model_name.strip() and st.session_state.get("auth_token"):
            if st.button("Save Custom Bike to My List"):
                try:
                    api_client.create_bike_model(
                        {
                            "brand": bike_brand or "Custom",
                            "model_name": bike_model_name.strip(),
                            "fuel_type": fuel_type,
                            "max_riders": 2,
                            "approx_mileage_kmpl": mileage,
                        }
                    )
                    st.success(f"Saved {bike_model_name.strip()}!")
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)

        src_place = render_location_selector(
            label=t("common.source"),
            state_key="bike_source",
            curated_locations=curated_locs,
            default_place={"name": "Kukatpally", "city": "Hyderabad", "state": "Telangana", "latitude": 17.4849, "longitude": 78.4138},
            pick_target_name="bike_source",
        )
        dst_place = render_location_selector(
            label=t("common.destination"),
            state_key="bike_dest",
            curated_locations=curated_locs,
            default_place={"name": "HITEC City", "city": "Hyderabad", "state": "Telangana", "latitude": 17.4435, "longitude": 78.3772},
            pick_target_name="bike_destination",
        )

        # Resolve city petrol default
        city_key = src_place.get("city") or src_place.get("name") or "Hyderabad"
        if st.session_state.get("bike_petrol_city") != city_key:
            try:
                pinfo = api_client.get_petrol_by_city(city_key, src_place.get("state") or "")
                st.session_state["bike_petrol_price"] = float(pinfo["price_per_litre"])
                st.session_state["bike_petrol_label"] = pinfo["freshness_label"]
                st.session_state["bike_petrol_city"] = city_key
            except ApiError:
                st.session_state.setdefault("bike_petrol_price", 107.41)
                st.session_state.setdefault("bike_petrol_label", "Configurable fallback")

        c_dist, c_price = st.columns(2)
        manual_km = c_dist.number_input("Custom Distance (km, 0 = Auto OSRM)", min_value=0.0, max_value=5000.0, value=0.0, step=0.5)
        petrol_price = c_price.number_input(
            f"Petrol ₹/L ({city_key})",
            min_value=10.0,
            max_value=300.0,
            value=float(st.session_state.get("bike_petrol_price", 107.41)),
            step=0.1,
        )
        st.caption(st.session_state.get("bike_petrol_label", "Editable reference estimate"))
        is_round_trip = st.checkbox(t("bike.roundTrip"), value=False)

        b_calc, b_save = st.columns(2)
        do_calc = b_calc.button(t("bike.calculate"), type="primary", use_container_width=True)
        do_save = b_save.button("Calculate & Save History", use_container_width=True)

        if do_calc or do_save:
            if do_save and not st.session_state.get("auth_token"):
                st.warning(t("common.loginRequired"))
            else:
                try:
                    with st.spinner("Calculating bike road distance & fuel cost..."):
                        res = api_client.calculate_bike(
                            {
                                "source": src_place.get("name") or "Manual Start",
                                "destination": dst_place.get("name") or "Manual End",
                                "source_lat": None if manual_km > 0 else src_place.get("latitude"),
                                "source_lng": None if manual_km > 0 else src_place.get("longitude"),
                                "dest_lat": None if manual_km > 0 else dst_place.get("latitude"),
                                "dest_lng": None if manual_km > 0 else dst_place.get("longitude"),
                                "distance_km": manual_km if manual_km > 0 else None,
                                "bike_model_name": f"{bike_brand} {bike_model_name}".strip() if use_custom else bike_model_name,
                                "fuel_type": fuel_type or default_fuel,
                                "rider_count": rider_count,
                                "mileage_kmpl": mileage,
                                "petrol_price_per_litre": petrol_price,
                                "petrol_location": city_key,
                                "petrol_source_label": st.session_state.get("bike_petrol_label", "Editable rate"),
                                "is_round_trip": is_round_trip,
                                "save_to_history": do_save,
                            }
                        )
                    st.session_state["bike_calc_result"] = res
                    if do_save and res.get("saved_history_id"):
                        st.success("Saved bike trip to Travel History!")
                except ApiError as err:
                    st.error(err.message)

    with col_result:
        res = st.session_state.get("bike_calc_result")
        pick_target = st.session_state.get("map_pick_target")
        if pick_target in ("bike_source", "bike_destination"):
            st.info(f"Click on the map to set **{pick_target.replace('bike_', '').title()}**.")

        alt_routes = (res or {}).get("alternative_routes") or []
        alt_idx = 0
        if len(alt_routes) > 1:
            alt_idx = st.radio(
                "Compare Road Routes",
                options=range(len(alt_routes)),
                format_func=lambda i: f"{alt_routes[i]['label']}: {alt_routes[i]['distance_km']} km · ~{alt_routes[i]['duration_min']} min · ₹{alt_routes[i]['cost_inr']:.2f}",
                horizontal=True,
            )

        active_geom = (alt_routes[alt_idx]["geometry"] if alt_routes else None) or (res or {}).get("route_geometry") or []
        clicked = render_route_map(
            geometry=active_geom,
            start_marker=src_place if src_place.get("latitude") is not None else None,
            end_marker=dst_place if dst_place.get("latitude") is not None else None,
            transport_type="bike",
            traffic=(res or {}).get("traffic"),
            height=340,
            key="bike_planner_map",
        )
        if clicked and pick_target in ("bike_source", "bike_destination"):
            try:
                rev = api_client.geocode_reverse(clicked[0], clicked[1])
                resolved = {
                    "name": rev["name"],
                    "city": rev.get("city", ""),
                    "state": rev.get("state", ""),
                    "latitude": rev["latitude"],
                    "longitude": rev["longitude"],
                }
                if pick_target == "bike_source":
                    st.session_state["bike_source"] = resolved
                else:
                    st.session_state["bike_dest"] = resolved
                st.session_state["map_pick_target"] = None
                st.rerun()
            except ApiError as err:
                st.error(err.message)

        if res:
            if res.get("distance_warning"):
                st.warning(res["distance_warning"])

            k1, k2 = st.columns(2)
            k1.metric(
                t("bike.oneWaySummary"),
                f"₹{res['one_way_cost_inr']:.2f}",
                f"{res['one_way_distance_km']} km · {res['one_way_fuel_litres']} L",
            )
            k2.metric(
                t("bike.roundTripSummary"),
                f"₹{res['round_trip_cost_inr']:.2f}",
                f"{res['round_trip_distance_km']} km · {res['round_trip_fuel_litres']} L",
            )

            st.success(
                f"**Active Calculation ({'Round-Trip' if res['is_round_trip'] else 'One-Way'}):** "
                f"{res['active_fuel_litres']} L petrol = **₹{res['active_cost_inr']:.2f}** "
                f"(~{res['estimated_duration_min']} min · {res['distance_source']})"
            )

            if st.button("Log Petrol Expense to Budget", use_container_width=True):
                if not st.session_state.get("auth_token"):
                    st.warning(t("common.loginRequired"))
                else:
                    try:
                        api_client.create_expense(
                            {
                                "transport_type": "bike",
                                "amount_inr": res["active_cost_inr"],
                                "source": res.get("source"),
                                "destination": res.get("destination"),
                                "distance_km": res["active_distance_km"],
                                "fuel_litres": res["active_fuel_litres"],
                                "petrol_price_per_litre": res["petrol_price_per_litre"],
                                "mileage_used_kmpl": res["mileage_kmpl"],
                                "notes": f"{res['bike_model_name']} ({res['rider_count']} riders)",
                            }
                        )
                        st.success("Petrol expense logged to Budget Manager.")
                    except ApiError as err:
                        st.error(err.message)


def _render_petrol_directory_tab() -> None:
    st.info(
        "Transparency Notice: Seed petrol prices are configurable reference estimates—not a live pump feed. Add your local pump rate below when signed in."
    )

    col_add, col_table = st.columns([1, 1.8], gap="large")
    with col_add:
        with st.form("manual_petrol_form"):
            st.markdown("#### Add Manual Petrol Rate")
            state = st.selectbox("State", ["Telangana", "Andhra Pradesh", "Karnataka", "Maharashtra", "Tamil Nadu", "Delhi"])
            city = st.text_input("City / Location", value="Hyderabad")
            price = st.number_input("Price per Litre (₹)", min_value=10.0, max_value=300.0, value=107.41, step=0.05)
            note = st.text_input("Source Note", value="Manually entered local petrol station rate")
            if st.form_submit_button("Save Manual Price", type="primary", use_container_width=True):
                if not st.session_state.get("auth_token"):
                    st.warning(t("common.loginRequired"))
                else:
                    try:
                        api_client.add_petrol_price(
                            {
                                "location_name": city.strip(),
                                "state": state,
                                "price_per_litre": price,
                                "source_note": note.strip(),
                            }
                        )
                        st.success(f"Saved ₹{price:.2f}/L for {city}.")
                        st.rerun()
                    except ApiError as err:
                        st.error(err.message)

    with col_table:
        state_filter = st.selectbox("Filter by State", ["All", "Telangana", "Andhra Pradesh"])
        try:
            prices = api_client.list_petrol_prices(state=None if state_filter == "All" else state_filter)
            if prices:
                df = pd.DataFrame(prices)[["location_name", "state", "price_per_litre", "price_date", "source_type", "source_note"]]
                df.columns = ["City", "State", "₹/Litre", "Date", "Source Type", "Notes"]
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("No petrol price entries found.")
        except ApiError as err:
            st.error(err.message)
