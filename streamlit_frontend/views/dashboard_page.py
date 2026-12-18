"""Authenticated User Dashboard page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client
from api_client import ApiError
from components.auth_ui import require_login_notice
from i18n_helper import t


def render_dashboard_page() -> None:
    if not require_login_notice():
        return

    user = st.session_state["current_user"]
    st.subheader(f"{t('dashboard.welcome')}, {user['full_name']}")
    st.caption(f"{user.get('home_city', 'Hyderabad')} · Daily & monthly mobility overview")

    try:
        with st.spinner("Loading dashboard metrics..."):
            summary = api_client.get_budget_summary()
            history = api_client.list_history()
            favourites = api_client.list_favourites()
    except ApiError as err:
        st.error(err.message)
        return

    m1, m2, m3 = st.columns(3)
    m1.metric(
        t("dashboard.dailySpend"),
        f"₹{summary['today_spent_inr']:.2f}",
        f"Limit ₹{summary['daily_limit_inr']:.0f} ({summary['daily_utilization_pct']}%)",
    )
    m2.metric(
        t("dashboard.monthlySpend"),
        f"₹{summary['month_spent_inr']:.2f}",
        f"Limit ₹{summary['monthly_limit_inr']:.0f} ({summary['monthly_utilization_pct']}%)",
    )
    m3.metric(
        t("dashboard.remainingBudget"),
        f"₹{summary['monthly_remaining_inr']:.2f}",
        "Exceeded" if summary["monthly_exceeded"] else "On Track",
        delta_color="inverse" if summary["monthly_exceeded"] else "normal",
    )

    if summary.get("daily_exceeded") or summary.get("monthly_exceeded"):
        st.error(t("budget.exceededBanner"))
    elif summary.get("daily_warning") or summary.get("monthly_warning"):
        st.warning(t("budget.warningBanner"))

    st.divider()
    col_chart, col_recent = st.columns([1, 1.3], gap="large")

    with col_chart:
        st.markdown(f"#### {t('dashboard.modeBreakdown')}")
        breakdown = summary.get("breakdown_by_mode") or {"metro": 0.0, "bus": 0.0, "bike": 0.0}
        df_mode = pd.DataFrame(
            {
                "Transport Mode": [t("transport.metro"), t("transport.bus"), t("transport.bike")],
                "Spent (₹)": [breakdown.get("metro", 0.0), breakdown.get("bus", 0.0), breakdown.get("bike", 0.0)],
            }
        ).set_index("Transport Mode")
        st.bar_chart(df_mode, color="#24765A")

    with col_recent:
        st.markdown(f"#### {t('dashboard.recentJourneys')}")
        if not history:
            st.info(t("common.noData"))
        else:
            for item in history[:5]:
                st.markdown(
                    f"- **{item['source']} → {item['destination']}** "
                    f"(`{item['transport_type'].upper()}` · {item['distance_km']} km · "
                    f"**₹{item['estimated_cost_inr']:.2f}** · {item['journey_date']})"
                )

    st.divider()
    st.markdown(f"#### {t('dashboard.favouriteRoutes')}")
    if not favourites:
        st.info("No saved favourite routes yet. Save routes from the Journey Planner or Favourites page.")
    else:
        cols = st.columns(min(3, len(favourites)))
        for idx, fav in enumerate(favourites[:3]):
            with cols[idx]:
                st.markdown(f"**{fav.get('label') or fav['source']}**")
                st.caption(f"{fav['source']} → {fav['destination']} ({fav['preferred_transport']})")
                if st.button("Compare Now", key=f"dash_fav_{fav['id']}"):
                    st.session_state["planner_source"] = {"name": fav["source"]}
                    st.session_state["planner_dest"] = {"name": fav["destination"]}
                    st.session_state["planner_autosearch"] = True
                    st.session_state["active_page"] = "Journey Planner"
                    st.rerun()
