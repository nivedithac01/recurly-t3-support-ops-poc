"""
Recurly T3 Support Operations POC
===================================
Streamlit dashboard demonstrating Tier 3 support capabilities:
- Tier escalation queue (T1 -> T2 -> T3) with mock ticket data
- API health monitoring panel (REST endpoint status checks)
- Bug reproduction tracker (issues handed to engineering)
- SLA compliance metrics dashboard
- Knowledge base article generator (auto-creates docs from resolved tickets)

Author: Niveditha Cherukuri
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from data_generator import (
    generate_tickets,
    generate_api_health,
    generate_bugs,
    generate_sla_metrics,
    generate_kb_templates,
)

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="T3 Support Operations Dashboard",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Cache data generation so it persists across reruns
# ---------------------------------------------------------------------------

@st.cache_data(ttl=300)
def load_tickets():
    return pd.DataFrame(generate_tickets(60))

@st.cache_data(ttl=300)
def load_api_health():
    return pd.DataFrame(generate_api_health(10))

@st.cache_data(ttl=300)
def load_bugs():
    return pd.DataFrame(generate_bugs(25))

@st.cache_data(ttl=300)
def load_sla_metrics():
    return pd.DataFrame(generate_sla_metrics(30))

@st.cache_data(ttl=300)
def load_kb_templates():
    return generate_kb_templates()


# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
st.sidebar.title("T3 Support Ops")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate to:",
    [
        "Escalation Queue",
        "API Health Monitor",
        "Bug Reproduction Tracker",
        "SLA Compliance",
        "Knowledge Base Generator",
    ],
)
st.sidebar.markdown("---")
st.sidebar.markdown(
    "**POC by** [Niveditha Cherukuri](https://github.com/nivedithac01)  \n"
    "Built for Recurly T3 Global Support Engineer role"
)

if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()


# ═══════════════════════════════════════════════════════════════════════════
# Page 1: Escalation Queue
# ═══════════════════════════════════════════════════════════════════════════
if page == "Escalation Queue":
    st.title("Tier Escalation Queue")
    st.markdown(
        "Real-time view of support tickets across T1, T2, and T3 tiers.  \n"
        "Demonstrates queue management, escalation routing, and priority triage."
    )

    df = load_tickets()

    # KPI cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Open Tickets", len(df[df["status"].isin(["Open", "In Progress", "Awaiting Engineering"])]))
    with col2:
        st.metric("T3 Escalations", len(df[df["tier"] == "T3"]))
    with col3:
        awaiting = len(df[df["status"] == "Awaiting Engineering"])
        st.metric("Awaiting Engineering", awaiting)
    with col4:
        resolved = df[df["status"].isin(["Resolved", "Closed"])]
        if len(resolved) > 0 and resolved["sla_met"].notna().any():
            sla_rate = resolved["sla_met"].mean() * 100
            st.metric("SLA Compliance", f"{sla_rate:.1f}%")
        else:
            st.metric("SLA Compliance", "N/A")

    st.markdown("---")

    # Filters
    fcol1, fcol2, fcol3 = st.columns(3)
    with fcol1:
        tier_filter = st.multiselect("Filter by Tier", ["T1", "T2", "T3"], default=["T1", "T2", "T3"])
    with fcol2:
        status_filter = st.multiselect(
            "Filter by Status",
            df["status"].unique().tolist(),
            default=df["status"].unique().tolist(),
        )
    with fcol3:
        priority_filter = st.multiselect(
            "Filter by Priority",
            df["priority"].unique().tolist(),
            default=df["priority"].unique().tolist(),
        )

    filtered = df[
        (df["tier"].isin(tier_filter))
        & (df["status"].isin(status_filter))
        & (df["priority"].isin(priority_filter))
    ]

    # Charts
    ch1, ch2 = st.columns(2)
    with ch1:
        tier_counts = filtered["tier"].value_counts().reset_index()
        tier_counts.columns = ["Tier", "Count"]
        fig = px.bar(
            tier_counts, x="Tier", y="Count", color="Tier",
            color_discrete_map={"T1": "#2196F3", "T2": "#FF9800", "T3": "#F44336"},
            title="Tickets by Tier",
        )
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        cat_counts = filtered["category"].value_counts().head(8).reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig2 = px.bar(
            cat_counts, x="Count", y="Category", orientation="h",
            title="Top Issue Categories", color="Count",
            color_continuous_scale="Reds",
        )
        fig2.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig2, use_container_width=True)

    # Ticket table
    st.subheader("Ticket Details")
    display_cols = [
        "ticket_id", "tier", "priority", "status", "category",
        "merchant", "assigned_agent", "assigned_engineer",
        "escalated_from", "resolution_hours", "sla_met",
    ]
    st.dataframe(
        filtered[display_cols].sort_values(["tier", "priority"], ascending=[False, True]),
        use_container_width=True,
        height=400,
    )


# ═══════════════════════════════════════════════════════════════════════════
# Page 2: API Health Monitor
# ═══════════════════════════════════════════════════════════════════════════
elif page == "API Health Monitor":
    st.title("REST API Health Monitoring")
    st.markdown(
        "Endpoint status checks for the subscription billing platform.  \n"
        "Monitors response times, HTTP status codes, and error patterns."
    )

    df = load_api_health()

    # Summary metrics
    total_checks = len(df)
    healthy_checks = len(df[df["healthy"]])
    uptime_pct = healthy_checks / total_checks * 100 if total_checks > 0 else 0
    avg_response = df[df["healthy"]]["response_ms"].mean()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Health Checks", total_checks)
    with col2:
        st.metric("Uptime", f"{uptime_pct:.1f}%")
    with col3:
        st.metric("Avg Response (healthy)", f"{avg_response:.0f}ms")
    with col4:
        error_count = len(df[~df["healthy"]])
        st.metric("Errors Detected", error_count)

    st.markdown("---")

    # Per-endpoint health
    st.subheader("Endpoint Health Summary")
    endpoint_health = (
        df.groupby(["endpoint", "method", "service"])
        .agg(
            checks=("healthy", "count"),
            healthy=("healthy", "sum"),
            avg_response_ms=("response_ms", "mean"),
        )
        .reset_index()
    )
    endpoint_health["uptime_pct"] = (
        endpoint_health["healthy"] / endpoint_health["checks"] * 100
    ).round(1)
    endpoint_health["avg_response_ms"] = endpoint_health["avg_response_ms"].round(0)

    st.dataframe(endpoint_health, use_container_width=True)

    # Charts
    ch1, ch2 = st.columns(2)
    with ch1:
        fig = px.bar(
            endpoint_health, x="endpoint", y="uptime_pct", color="uptime_pct",
            color_continuous_scale=["#F44336", "#FF9800", "#4CAF50"],
            title="Uptime % by Endpoint",
            range_color=[70, 100],
        )
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        status_dist = df["status_code"].value_counts().reset_index()
        status_dist.columns = ["Status Code", "Count"]
        status_dist["Status Code"] = status_dist["Status Code"].astype(str)
        fig2 = px.pie(
            status_dist, values="Count", names="Status Code",
            title="HTTP Status Code Distribution",
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Error log
    st.subheader("Recent Errors")
    errors = df[~df["healthy"]].sort_values("checked_at", ascending=False)
    if len(errors) > 0:
        st.dataframe(
            errors[["endpoint", "method", "service", "status_code", "error_message", "checked_at"]],
            use_container_width=True,
            height=300,
        )
    else:
        st.success("No errors detected in recent health checks.")


# ═══════════════════════════════════════════════════════════════════════════
# Page 3: Bug Reproduction Tracker
# ═══════════════════════════════════════════════════════════════════════════
elif page == "Bug Reproduction Tracker":
    st.title("Bug Reproduction Tracker")
    st.markdown(
        "Track bugs reproduced by T3 support and handed off to engineering.  \n"
        "Includes reproduction steps, JSON payloads, and affected API endpoints."
    )

    df = load_bugs()

    # Summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Bugs Tracked", len(df))
    with col2:
        reproduced = len(df[df["status"] != "New"])
        st.metric("Reproduced", reproduced)
    with col3:
        assigned = len(df[df["assigned_engineer"].notna()])
        st.metric("Assigned to Engineering", assigned)
    with col4:
        fixed = len(df[df["status"].isin(["Fix Deployed", "Verified"])])
        st.metric("Fixed/Verified", fixed)

    st.markdown("---")

    # Filters
    fcol1, fcol2 = st.columns(2)
    with fcol1:
        sev_filter = st.multiselect("Severity", df["severity"].unique().tolist(), default=df["severity"].unique().tolist())
    with fcol2:
        stat_filter = st.multiselect("Status", df["status"].unique().tolist(), default=df["status"].unique().tolist())

    filtered = df[(df["severity"].isin(sev_filter)) & (df["status"].isin(stat_filter))]

    # Charts
    ch1, ch2 = st.columns(2)
    with ch1:
        sev_counts = filtered["severity"].value_counts().reset_index()
        sev_counts.columns = ["Severity", "Count"]
        fig = px.pie(
            sev_counts, values="Count", names="Severity",
            title="Bugs by Severity",
            color="Severity",
            color_discrete_map={
                "Critical": "#F44336", "Major": "#FF9800",
                "Minor": "#2196F3", "Trivial": "#9E9E9E",
            },
        )
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        status_counts = filtered["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig2 = px.bar(
            status_counts, x="Status", y="Count", color="Status",
            title="Bugs by Status",
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Bug detail table
    st.subheader("Bug Details")
    st.dataframe(
        filtered[[
            "bug_id", "title", "severity", "status",
            "reported_by", "reproduced_by", "assigned_engineer",
            "api_endpoint_affected", "reported_at",
        ]].sort_values("reported_at", ascending=False),
        use_container_width=True,
        height=350,
    )

    # Expandable bug detail
    st.subheader("Bug Deep Dive")
    selected_bug = st.selectbox("Select a bug to view details:", filtered["bug_id"].tolist())
    if selected_bug:
        bug = filtered[filtered["bug_id"] == selected_bug].iloc[0]
        with st.expander(f"{bug['bug_id']} - {bug['title']}", expanded=True):
            st.markdown(f"**Severity:** {bug['severity']} | **Status:** {bug['status']}")
            st.markdown(f"**Reported by:** {bug['reported_by']} | **Reproduced by:** {bug['reproduced_by'] or 'Pending'}")
            st.markdown(f"**Assigned Engineer:** {bug['assigned_engineer'] or 'Unassigned'}")
            st.markdown(f"**Affected Endpoint:** `{bug['api_endpoint_affected']}`")
            st.markdown("**Reproduction Steps:**")
            st.code(bug["reproduction_steps"])
            st.markdown("**Sample JSON Payload:**")
            st.json(bug["json_payload_sample"])
            if bug["resolution_notes"]:
                st.success(f"Resolution: {bug['resolution_notes']}")


# ═══════════════════════════════════════════════════════════════════════════
# Page 4: SLA Compliance
# ═══════════════════════════════════════════════════════════════════════════
elif page == "SLA Compliance":
    st.title("SLA Compliance Metrics")
    st.markdown(
        "Daily SLA compliance tracking against Service Level Objectives.  \n"
        "Monitors KPIs including resolution time, escalation rate, and CSAT."
    )

    df = load_sla_metrics()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    # Summary KPIs
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        avg_compliance = df["compliance_pct"].mean()
        st.metric("Avg SLA Compliance", f"{avg_compliance:.1f}%")
    with col2:
        avg_resolution = df["avg_resolution_hours"].mean()
        st.metric("Avg Resolution Time", f"{avg_resolution:.1f}h")
    with col3:
        total_escalations = df["t3_escalations"].sum()
        st.metric("Total T3 Escalations", total_escalations)
    with col4:
        avg_csat = df["csat_score"].mean()
        st.metric("Avg CSAT Score", f"{avg_csat:.1f}/5.0")

    st.markdown("---")

    # SLA compliance trend
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["compliance_pct"],
        mode="lines+markers", name="SLA Compliance %",
        line=dict(color="#4CAF50", width=2),
        fill="tozeroy", fillcolor="rgba(76,175,80,0.1)",
    ))
    fig.add_hline(y=95, line_dash="dash", line_color="red", annotation_text="95% Target")
    fig.update_layout(title="Daily SLA Compliance Trend", yaxis_title="Compliance %", xaxis_title="Date")
    st.plotly_chart(fig, use_container_width=True)

    # Multi-metric chart
    ch1, ch2 = st.columns(2)
    with ch1:
        fig2 = px.bar(
            df, x="date", y="t3_escalations",
            title="Daily T3 Escalations",
            color="t3_escalations", color_continuous_scale="Reds",
        )
        st.plotly_chart(fig2, use_container_width=True)

    with ch2:
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            x=df["date"], y=df["csat_score"],
            mode="lines+markers", name="CSAT",
            line=dict(color="#2196F3"),
        ))
        fig3.add_hline(y=4.5, line_dash="dash", line_color="orange", annotation_text="4.5 Target")
        fig3.update_layout(title="Customer Satisfaction Trend", yaxis_title="CSAT Score")
        st.plotly_chart(fig3, use_container_width=True)

    # Operational metrics
    ch3, ch4 = st.columns(2)
    with ch3:
        fig4 = px.bar(
            df, x="date", y="bugs_reproduced",
            title="Bugs Reproduced Daily",
            color="bugs_reproduced", color_continuous_scale="Oranges",
        )
        st.plotly_chart(fig4, use_container_width=True)

    with ch4:
        fig5 = px.bar(
            df, x="date", y="qa_reviews_completed",
            title="QA Reviews Completed Daily",
            color="qa_reviews_completed", color_continuous_scale="Blues",
        )
        st.plotly_chart(fig5, use_container_width=True)

    # Raw data
    st.subheader("Daily Metrics Table")
    st.dataframe(df, use_container_width=True, height=300)


# ═══════════════════════════════════════════════════════════════════════════
# Page 5: Knowledge Base Generator
# ═══════════════════════════════════════════════════════════════════════════
elif page == "Knowledge Base Generator":
    st.title("Knowledge Base Article Generator")
    st.markdown(
        "Auto-generate technical documentation from resolved ticket patterns.  \n"
        "Templates cover common T3 support scenarios for team enablement."
    )

    templates = load_kb_templates()
    tickets_df = load_tickets()

    # Resolved tickets for article generation
    resolved = tickets_df[tickets_df["status"].isin(["Resolved", "Closed"])]

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Available Templates", len(templates))
    with col2:
        st.metric("Resolved Tickets (source material)", len(resolved))

    st.markdown("---")

    # Template browser
    st.subheader("Article Templates")
    for i, tmpl in enumerate(templates):
        with st.expander(f"{tmpl['title']} ({tmpl['category']})"):
            st.markdown(tmpl["template"])
            st.markdown("---")
            st.caption("Use this template to document similar issues found in resolved tickets.")

    st.markdown("---")

    # Article generator
    st.subheader("Generate New Article")
    st.markdown("Select a resolved ticket category to auto-generate a knowledge base article draft.")

    categories = resolved["category"].unique().tolist()
    if categories:
        selected_category = st.selectbox("Select issue category:", categories)
        category_tickets = resolved[resolved["category"] == selected_category]

        if st.button("Generate Article Draft"):
            st.markdown(f"### KB Article: {selected_category}")
            st.markdown(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            st.markdown(f"**Based on:** {len(category_tickets)} resolved tickets")
            st.markdown("---")

            article = f"""## {selected_category}

### Overview
This article documents the resolution pattern for **{selected_category}** issues
based on {len(category_tickets)} resolved support tickets.

### Symptoms
- Merchants report issues related to {selected_category.lower()}
- Tickets typically escalated from Tier {category_tickets['tier'].mode().iloc[0] if len(category_tickets) > 0 else '1'} support

### Common Root Causes
1. API payload validation failure
2. Configuration mismatch between merchant settings and platform defaults
3. Timing issue during concurrent operations

### Resolution Steps
1. Verify the merchant account configuration via `/v2/accounts`
2. Check recent API call logs for error responses
3. Review JSON payload structure against API documentation
4. Test with corrected payload using Postman
5. Confirm resolution with the merchant

### Prevention
- Add validation checks for common payload errors
- Update monitoring alerts for this error pattern
- Add this scenario to T1/T2 training materials

### Related Tickets
"""
            for _, ticket in category_tickets.head(5).iterrows():
                article += f"- {ticket['ticket_id']} ({ticket['priority']}) - {ticket['merchant']}\n"

            st.markdown(article)

            st.download_button(
                label="Download Article as Markdown",
                data=article,
                file_name=f"kb_{selected_category.lower().replace(' ', '_')}.md",
                mime="text/markdown",
            )
    else:
        st.info("No resolved tickets available to generate articles from. Refresh data to load new tickets.")
