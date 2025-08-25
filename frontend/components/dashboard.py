"""
Main dashboard component for AuroraAlert frontend.
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import altair as alt
from .charts import plot_flare_probability, plot_solar_data, plot_risk_distribution

def render_dashboard(summary_data, prediction_data, solar_data):
    timestamp = summary_data.get("timestamp", "N/A")
    if timestamp != "N/A":
        display_time = datetime.fromisoformat(timestamp).strftime("%Y-%m-%d %H:%M:%S UTC")
    else:
        display_time = "N/A"
    
    max_prob = summary_data.get("max_probability", 0)
    if max_prob >= 0.3:
        alert_level = "HIGH"
        alert_color = "red"
    elif max_prob >= 0.1:
        alert_level = "MEDIUM"
        alert_color = "orange"
    else:
        alert_level = "LOW"
        alert_color = "green"
    
    st.markdown(f"""
    <div class="header-section">
        <div class="header-row">
            <div class="header-item">
                <div class="header-label">Current Alert Level</div>
                <div class="header-value" style="color:{alert_color}">{alert_level}</div>
            </div>
            <div class="header-item">
                <div class="header-label">Maximum Risk</div>
                <div class="header-value">{max_prob:.2%}</div>
            </div>
            <div class="header-item">
                <div class="header-label">Last Updated</div>
                <div class="header-value">{display_time}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### Solar Flare Probability")
        if prediction_data and "predictions" in prediction_data:
            predictions_df = pd.DataFrame(prediction_data["predictions"])
            if not predictions_df.empty and "time" in predictions_df.columns:
                predictions_df["time"] = pd.to_datetime(predictions_df["time"])
                st.altair_chart(plot_flare_probability(predictions_df), use_container_width=True)
            else:
                st.warning("No valid prediction data to display")
        else:
            st.warning("No prediction data available")
    
    with col2:
        st.markdown("### Risk Distribution")
        if summary_data and "risk_distribution" in summary_data:
            risk_data = summary_data["risk_distribution"]
            st.altair_chart(plot_risk_distribution(risk_data), use_container_width=True)
            st.markdown("#### Risk Breakdown")
            for risk, count in risk_data.items():
                color = "green" if risk == "Low" else "orange" if risk == "Medium" else "red"
                st.markdown(f"<span style='color:{color}'>{risk}</span>: {count} data points", unsafe_allow_html=True)
        else:
            st.warning("No risk distribution data available")
    
    st.markdown("---")
    st.markdown("### Current Solar Conditions")
    
    if solar_data and "data" in solar_data:
        solar_df = pd.DataFrame(solar_data["data"])
        if not solar_df.empty:
            if "time_tag" in solar_df.columns:
                solar_df["time_tag"] = pd.to_datetime(solar_df["time_tag"])
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("Solar Wind Speed")
                    st.altair_chart(plot_solar_data(solar_df, "time_tag", "speed", "Solar Wind Speed (km/s)", color="blue"), use_container_width=True)
                with col2:
                    st.subheader("X-ray Flux")
                    st.altair_chart(plot_solar_data(solar_df, "time_tag", "flux", "X-ray Flux", color="red", use_log_scale=True), use_container_width=True)
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("Magnetic Field Strength")
                    st.altair_chart(plot_solar_data(solar_df, "time_tag", "bt", "Total Field Strength (nT)", color="green"), use_container_width=True)
                with col2:
                    st.subheader("Proton Density")
                    st.altair_chart(plot_solar_data(solar_df, "time_tag", "density", "Proton Density (p/cm³)", color="purple"), use_container_width=True)
            else:
                st.warning("Solar data missing time information")
        else:
            st.warning("No solar data points available")
    else:
        st.warning("No solar data available")
    
    st.markdown("---")
    st.markdown("### Highest Risk Period Details")
    
    if summary_data and "highest_risk" in summary_data:
        highest_risk = summary_data["highest_risk"]
        risk_time = datetime.fromisoformat(highest_risk["time"]).strftime("%Y-%m-%d %H:%M:%S UTC") if "time" in highest_risk else "N/A"
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Time", risk_time)
        col2.metric("Probability", f"{highest_risk.get('flare_probability', 0):.2%}")
        col3.metric("Risk Level", highest_risk.get("risk_level", "N/A"))
        col4.metric("Predicted Class", highest_risk.get("predicted_class", "N/A"))
    else:
        st.warning("No highest risk data available")
    
    st.markdown("---")
    with st.expander("View Raw Prediction Data"):
        if prediction_data and "predictions" in prediction_data:
            st.dataframe(pd.DataFrame(prediction_data["predictions"]))
        else:
            st.warning("No prediction data available")
    
    with st.expander("View Raw Solar Data"):
        if solar_data and "data" in solar_data:
            st.dataframe(pd.DataFrame(solar_data["data"]))
        else:
            st.warning("No solar data available")
