"""Profile, Regional Language Assistant & Default Mobility Preferences page."""

from __future__ import annotations

import streamlit as st

import api_client
from api_client import ApiError
from components.auth_ui import require_login_notice
from i18n_helper import LANGUAGE_LABELS, t


def render_profile_settings_page() -> None:
    if not require_login_notice():
        return

    user = st.session_state["current_user"]
    st.subheader(f"{t('nav.profile')} & Settings")
    st.caption(f"Account: {user['email']} · Member since {str(user.get('created_at', ''))[:10]}")

    try:
        prefs = api_client.get_preferences()
        bikes = api_client.list_bike_models()
    except ApiError as err:
        st.error(err.message)
        return

    bike_names = [b["model_name"] for b in bikes] or ["Hero Splendor Plus"]
    cur_bike = prefs.get("preferred_bike_model") or bike_names[0]
    bike_idx = bike_names.index(cur_bike) if cur_bike in bike_names else 0

    lang_codes = ["en", "te", "hi"]
    cur_lang = prefs.get("preferred_language", "en")
    lang_idx = lang_codes.index(cur_lang) if cur_lang in lang_codes else 0

    with st.form("profile_settings_form"):
        c1, c2 = st.columns(2)
        full_name = c1.text_input("Full Name", value=user.get("full_name", ""))
        home_city = c2.text_input("Home City", value=user.get("home_city", "Hyderabad"))
        phone = c1.text_input("Phone", value=user.get("phone") or "")
        pref_lang = c2.selectbox(
            "Regional Language Assistant",
            lang_codes,
            index=lang_idx,
            format_func=lambda code: LANGUAGE_LABELS[code],
        )

        st.divider()
        c3, c4 = st.columns(2)
        pref_bike = c3.selectbox("Preferred Bike Model", bike_names, index=bike_idx)
        def_mileage = c4.number_input("Default Mileage (km/L)", min_value=5.0, max_value=150.0, value=float(prefs.get("default_mileage_kmpl") or 40.0), step=0.5)
        pref_city = c3.text_input("Preferred Petrol City", value=prefs.get("preferred_petrol_city") or "Hyderabad")
        pref_price = c4.number_input("Default Petrol Price (₹/L)", min_value=10.0, max_value=300.0, value=float(prefs.get("preferred_petrol_price") or 107.41), step=0.1)

        if st.form_submit_button(t("common.save"), type="primary", use_container_width=True):
            try:
                updated_user = api_client.update_me(full_name=full_name.strip(), phone=phone.strip(), home_city=home_city.strip())
                updated_prefs = api_client.update_preferences(
                    {
                        "preferred_language": pref_lang,
                        "preferred_bike_model": pref_bike,
                        "default_mileage_kmpl": def_mileage,
                        "preferred_petrol_city": pref_city.strip(),
                        "preferred_petrol_price": pref_price,
                    }
                )
                updated_user["preferences"] = updated_prefs
                st.session_state["current_user"] = updated_user
                st.session_state["language"] = pref_lang
                st.success("Profile and mobility preferences saved!")
                st.rerun()
            except ApiError as err:
                st.error(err.message)
