"""Daily & Monthly Travel Budget Manager and Expense Tracking page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client
from api_client import ApiError
from components.auth_ui import require_login_notice
from i18n_helper import t


def render_budget_page() -> None:
    if not require_login_notice():
        return

    st.subheader(t("budget.title"))

    try:
        summary = api_client.get_budget_summary()
        expenses = api_client.list_expenses()
    except ApiError as err:
        st.error(err.message)
        return

    if summary.get("daily_exceeded") or summary.get("monthly_exceeded"):
        st.error(t("budget.exceededBanner"))
    elif summary.get("daily_warning") or summary.get("monthly_warning"):
        st.warning(t("budget.warningBanner"))

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Today's Spend", f"₹{summary['today_spent_inr']:.2f}", f"{summary['daily_utilization_pct']}% of ₹{summary['daily_limit_inr']:.0f}")
    k2.metric("Daily Remaining", f"₹{summary['daily_remaining_inr']:.2f}")
    k3.metric("Monthly Spend", f"₹{summary['month_spent_inr']:.2f}", f"{summary['monthly_utilization_pct']}% of ₹{summary['monthly_limit_inr']:.0f}")
    k4.metric("Monthly Remaining", f"₹{summary['monthly_remaining_inr']:.2f}")

    st.divider()
    col_lim, col_exp = st.columns(2, gap="large")

    with col_lim:
        with st.form("budget_limits_form"):
            st.markdown(f"#### {t('budget.updateLimits')}")
            d_lim = st.number_input(t("budget.dailyLimit"), min_value=0.0, value=float(summary["daily_limit_inr"]), step=10.0)
            m_lim = st.number_input(t("budget.monthlyLimit"), min_value=0.0, value=float(summary["monthly_limit_inr"]), step=50.0)
            warn_pct = st.number_input(t("budget.warningThreshold"), min_value=10.0, max_value=100.0, value=float(summary["warning_threshold_pct"]), step=5.0)
            if st.form_submit_button(t("budget.updateLimits"), type="primary", use_container_width=True):
                try:
                    api_client.upsert_budget(d_lim, m_lim, warn_pct)
                    st.success("Budget limits updated!")
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)

    with col_exp:
        with st.form("add_expense_form"):
            st.markdown(f"#### {t('budget.addExpense')}")
            c1, c2 = st.columns(2)
            mode = c1.selectbox(t("budget.mode"), ["metro", "bus", "bike"], format_func=lambda m: t(f"transport.{m}"))
            amount = c2.number_input(t("budget.amount"), min_value=1.0, value=45.0, step=1.0)
            c3, c4 = st.columns(2)
            src = c3.text_input("From (optional)")
            dst = c4.text_input("To (optional)")
            notes = st.text_input(t("budget.notes"), placeholder="e.g., Metro card top-up")
            if st.form_submit_button(t("budget.addExpense"), type="primary", use_container_width=True):
                try:
                    api_client.create_expense(
                        {
                            "transport_type": mode,
                            "amount_inr": amount,
                            "source": src.strip() or None,
                            "destination": dst.strip() or None,
                            "notes": notes.strip() or None,
                        }
                    )
                    st.success("Expense recorded!")
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)

    st.divider()
    ch1, ch2 = st.columns(2, gap="large")
    with ch1:
        st.markdown("#### Expenses by Mode")
        bd = summary.get("breakdown_by_mode") or {}
        df_bd = pd.DataFrame(
            {"Mode": [t("transport.metro"), t("transport.bus"), t("transport.bike")], "Amount (₹)": [bd.get("metro", 0.0), bd.get("bus", 0.0), bd.get("bike", 0.0)]}
        ).set_index("Mode")
        st.bar_chart(df_bd, color="#123B32")

    with ch2:
        st.markdown("#### 14-Day Spending Trend")
        trend = summary.get("daily_trend") or []
        if trend:
            df_tr = pd.DataFrame(trend)
            df_tr["date"] = df_tr["date"].str.slice(5)
            st.bar_chart(df_tr.set_index("date")["amount_inr"], color="#24765A")

    st.divider()
    st.markdown("#### Recorded Travel Expenses")
    if not expenses:
        st.info(t("common.noData"))
    else:
        for exp in expenses:
            c1, c2, c3, c4 = st.columns([1.2, 2.5, 1, 0.8])
            c1.write(f"**{exp['expense_date']}** · `{exp['transport_type'].upper()}`")
            route_txt = f"{exp.get('source')} → {exp.get('destination')}" if exp.get("source") and exp.get("destination") else ""
            c2.write(f"{route_txt} {('(' + exp['notes'] + ')') if exp.get('notes') else ''}")
            c3.write(f"**₹{exp['amount_inr']:.2f}**")
            if c4.button("Delete", key=f"del_exp_{exp['id']}"):
                try:
                    api_client.delete_expense(exp["id"])
                    st.rerun()
                except ApiError as err:
                    st.error(err.message)
