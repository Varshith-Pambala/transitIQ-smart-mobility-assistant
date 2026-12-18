"""Login, Registration, and JWT Session Management UI for Streamlit."""

from __future__ import annotations

import streamlit as st

import api_client
from api_client import ApiError
from i18n_helper import t


def sync_authenticated_user() -> None:
    """Refresh /api/auth/me if a JWT token exists in session_state."""
    token = st.session_state.get("auth_token")
    if token and not st.session_state.get("current_user"):
        try:
            user = api_client.get_me()
            st.session_state["current_user"] = user
            pref_lang = (user.get("preferences") or {}).get("preferred_language")
            if pref_lang in ("en", "te", "hi"):
                st.session_state["language"] = pref_lang
        except ApiError:
            st.session_state.pop("auth_token", None)
            st.session_state.pop("current_user", None)


def render_auth_page() -> None:
    """Render Login and Register tabs connected to FastAPI /api/auth endpoints."""
    st.subheader("Account Access — TransitIQ")
    st.caption("Sign in or create an account to save favourite routes, travel history, budgets, and language preferences.")

    tab_login, tab_register = st.tabs([t("nav.login"), t("nav.register")])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="commuter@example.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button(t("nav.login"), type="primary", use_container_width=True)

        if submitted:
            if not email.strip() or not password:
                st.warning("Please enter both email and password.")
            else:
                try:
                    with st.spinner("Authenticating..."):
                        data = api_client.login_user(email.strip(), password)
                    st.session_state["auth_token"] = data["access_token"]
                    st.session_state["current_user"] = data["user"]
                    pref_lang = (data["user"].get("preferences") or {}).get("preferred_language")
                    if pref_lang in ("en", "te", "hi"):
                        st.session_state["language"] = pref_lang
                    st.success(f"Welcome back, {data['user']['full_name']}!")
                    st.session_state["active_page"] = "Dashboard"
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)

    with tab_register:
        with st.form("register_form"):
            full_name = st.text_input("Full Name", placeholder="e.g., Sai Kiran Reddy")
            reg_email = st.text_input("Email Address", placeholder="commuter@example.com")
            reg_password = st.text_input("Password (minimum 6 characters)", type="password")
            col1, col2 = st.columns(2)
            home_city = col1.selectbox(
                "Home City",
                ["Hyderabad", "Warangal", "Karimnagar", "Vijayawada", "Visakhapatnam", "Tirupati", "Guntur"],
            )
            phone = col2.text_input("Phone (optional)", placeholder="+91...")
            reg_submit = st.form_submit_button(t("nav.register"), type="primary", use_container_width=True)

        if reg_submit:
            if len(full_name.strip()) < 2 or not reg_email.strip() or len(reg_password) < 6:
                st.warning("Please fill in your name (2+ chars), valid email, and password (6+ chars).")
            else:
                try:
                    with st.spinner("Creating your TransitIQ account..."):
                        data = api_client.register_user(
                            full_name=full_name.strip(),
                            email=reg_email.strip(),
                            password=reg_password,
                            home_city=home_city,
                            phone=phone.strip(),
                        )
                    st.session_state["auth_token"] = data["access_token"]
                    st.session_state["current_user"] = data["user"]
                    st.success("Account created successfully! Redirecting to Dashboard...")
                    st.session_state["active_page"] = "Dashboard"
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)


def require_login_notice() -> bool:
    """Return True if signed in; otherwise show friendly login prompt and return False."""
    if st.session_state.get("auth_token") and st.session_state.get("current_user"):
        return True
    st.info(t("common.loginRequired"))
    if st.button("Go to Login / Register", type="primary"):
        st.session_state["active_page"] = "Login / Register"
        st.rerun()
    return False
