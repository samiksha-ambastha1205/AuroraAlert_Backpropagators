import streamlit as st
import pandas as pd
import numpy as np
import requests
import time
import plotly.graph_objects as go
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import base64

# Configuration
BACKEND_URL = "http://localhost:8000/api"
EMAIL = "pranshubhale.engg@gmail.com"
APP_PASSWORD = "oaxlfmwroowsboms"

# Function to display popup alert for medium/high risk conditions
def show_alert_popup(risk_level, probability, flare_class):
    """
    Display a popup alert for medium/high risk conditions
    """
    # Determine background color based on risk level
    bg_color = "#FDC05D" if risk_level.lower() == "medium" else "#070423" 
    text_color = "#070423" if risk_level.lower() == "medium" else "#FDC05D"
    
    # Create the popup HTML
    popup_html = f"""
    <style>
        .alert-popup {{
            position: fixed;
            top: 80px;
            right: 20px;
            width: 320px;
            padding: 15px;
            background-color: {bg_color};
            color: {text_color};
            border-radius: 10px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.5);
            z-index: 9999;
            animation: slideIn 0.5s forwards, pulse 2s infinite;
        }}
        
        @keyframes slideIn {{
            0% {{ transform: translateX(400px); opacity: 0; }}
            100% {{ transform: translateX(0); opacity: 1; }}
        }}
        
        @keyframes pulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(253, 192, 93, 0.7); }}
            70% {{ box-shadow: 0 0 0 10px rgba(253, 192, 93, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(253, 192, 93, 0); }}
        }}
        
        .alert-title {{
            font-size: 18px;
            font-weight: bold;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
        }}
        
        .alert-warning-icon {{
            margin-right: 8px;
            font-size: 22px;
        }}
        
        .alert-content {{
            margin-bottom: 10px;
        }}
        
        .alert-dismiss {{
            text-align: right;
            font-size: 12px;
            cursor: pointer;
            opacity: 0.7;
        }}
        
        .alert-dismiss:hover {{
            opacity: 1;
        }}
    </style>
    
    <div class="alert-popup" id="storm-alert">
        <div class="alert-title">
            <span class="alert-warning-icon">⚠️</span> Solar Storm Alert
        </div>
        <div class="alert-content">
            <p><strong>{risk_level} Risk Detected ({probability:.1f}%)</strong></p>
            <p>Predicted flare class: {flare_class}</p>
            <p>Please monitor for updates and take appropriate precautions.</p>
        </div>
        <div class="alert-dismiss" onclick="document.getElementById('storm-alert').style.display='none'">
            Click to dismiss
        </div>
    </div>
    """
    
    # Display the popup
    st.markdown(popup_html, unsafe_allow_html=True)

# --- Custom CSS for the new design ---
def local_css():
    st.markdown("""
    <style>
        /* Color variables */
        :root {
            --primary: #05153b;      /* Delft Blue - updated */
            --secondary: #070423;    /* Black - updated */
            --highlight: #FDC05D;    /* Xanthous */
            --neutral: #D6D6D6;      /* Timberwolf */
            --text: #FFFFFF;         /* White */
        }
        
        /* Global styles */
        .main {
            background-color: var(--primary);
            color: var(--text);
        }
        
        .block-container {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
            max-width: 100% !important;
        }
        
        h1, h2, h3 {
            color: var(--text) !important;
        }

        /* Full screen hero section */
        .fullscreen-hero {
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            background-color: var(--primary);
            position: relative;
            overflow: hidden;
        }
        
        /* Navigation bar - moved to right */
        .nav-container {
    display: flex;
    justify-content: flex-start; /* push items to the left */
    background-color:#000000;
    padding-top: 1rem;
    border-bottom: 2px solid var(--highlight);
    padding-left: 30px;          /* left padding instead of right */
    position: fixed;
    top: 0;
    left: 0;                     /* anchor to left */
    width: 100%;                 /* full width bar */
    z-index: 1000;
    margin-top: 2rem;
}

        
        .nav-item {
            margin: 0 1rem;
            color: var(--text);
            text-decoration: none;
            font-weight: bold;
            transition: color 0.3s;
            padding: 0.3rem 0.8rem;
        }
        
        .nav-item:hover {
            color: var(--highlight);
        }
        
        .nav-item.active {
            color: var(--highlight);
            border-bottom: 2px solid var(--highlight);
        }
        
        /* Content section after scrolling */
        .content-section {
            padding: 4rem 2rem;
        }
        
        /* Cards and sections */
        .card {
            background-color: var(--secondary);
            border-radius: 10px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        /* Buttons */
        .stButton>button {
            background-color: var(--highlight) !important;
            color: var(--secondary) !important;
            font-weight: bold !important;
            border-radius: 5px;
            border: none;
            padding: 0.5rem 1rem;
        }

        .stButton>button:hover {
            background-color: var(--primary) !important;
            color: var(--highlight) !important;
        }
        
        /* Info boxes */
        .info-box {
            background-color: var(--neutral);
            color: var(--secondary);
            border-radius: 5px;
            padding: 1rem;
        }
        
        /* Risk boxes */
        .risk-low {
            background-color: var(--primary);
            color: var(--text);
            padding: 1rem;
            border-radius: 5px;
            margin-top: 1rem;
        }
        
        .risk-medium {
            background-color: var(--highlight);
            color: var(--secondary);
            padding: 1rem;
            border-radius: 5px;
            margin-top: 1rem;
        }
        
        .risk-high {
            background-color: var(--secondary);
            color: var(--highlight);
            padding: 1rem;
            border-radius: 5px;
            margin-top: 1rem;
        }
        
        /* Flexbox layout */
        .flex-container {
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            margin-bottom: 1.5rem;
        }
        
        .flex-item {
            background-color: var(--secondary);
            color: var(--text);
            border-radius: 5px;
            padding: 1rem;
            margin-right: 1rem;
            margin-bottom: 1rem;
            flex: 1;
            min-width: 200px;
            text-align: center;
        }
        
        .flex-item h3 {
            color: var(--highlight) !important;
            margin-bottom: 0.5rem;
        }
        
        /* Footer */
        .footer {
            background-color: var(--secondary);
            color: var(--text);
            padding: 2rem;
            text-align: center;
            margin-top: 3rem;
        }
        
        .footer a {
            color: var(--highlight);
            text-decoration: none;
        }
        
        /* Title - removed glow */
        @keyframes fadeIn {
            0% { opacity: 0; }
            100% { opacity: 1; }
        }
        
        .title-animation {
            font-size: 6rem;
            color: var(--text);
            text-align: center;
            font-weight: bold;
            margin: 0;
            padding: 0;
            animation: fadeIn 2s ease-out;
        }
        
        /* Hide Streamlit elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        
        /* Table styling */
        .dataframe {
            background-color: var(--neutral);
            color: var(--secondary);
            border-radius: 5px;
        }
        
        /* Video background */
        .background-video {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            object-fit: cover;
            opacity: 0.4;
            z-index: -1;
        }
        
        /* Page content padding for when nav is fixed */
        .page-content {
            padding-top: 4rem;
        }
        
        /* Scroll indicator */
        .scroll-indicator {
            position: absolute;
            bottom: 30px;
            left: 50%;
            transform: translateX(-50%);
            color: var(--text);
            font-size: 0.9rem;
            animation: fadeInOut 2s infinite;
            text-align: center;
        }
        
        @keyframes fadeInOut {
            0% { opacity: 0.3; transform: translateX(-50%) translateY(0); }
            50% { opacity: 1; transform: translateX(-50%) translateY(10px); }
            100% { opacity: 0.3; transform: translateX(-50%) translateY(0); }
        }
        
        /* Arrow down icon */
        .arrow-down {
            width: 0;
            height: 0;
            border-left: 10px solid transparent;
            border-right: 10px solid transparent;
            border-top: 10px solid var(--text);
            margin: 10px auto 0;
        }
    </style>
    """, unsafe_allow_html=True)

# Function to add navigation bar
def add_navigation(active_page):
    nav_html = """<div class="nav-container">"""
    pages = ["home", "live_prediction", "manual_prediction", "subscribe"]
    titles = ["HOME", "LIVE PREDICTION", "MANUAL PREDICTION", "SUBSCRIBE"]
    
    for i, page in enumerate(pages):
        active_class = "active" if page == active_page else ""
        nav_html += f"""<a href="?page={page}" class="nav-item {active_class}">{titles[i]}</a>"""
    nav_html += "</div>"
    st.markdown(nav_html, unsafe_allow_html=True)

# Function to display footer
def add_footer():
    st.markdown("""
    <div class="footer">
        <p>© 2025 AuroraAlert - Solar Storm Prediction System</p>
        <p><a href="https://github.com/samiksha-ambastha1205/Backpropagators_AuroraAlert" target="_blank">GitHub Repository</a></p>
        <p>Contact us: contact@auroraalert.com</p>
    </div>
    """, unsafe_allow_html=True)

# Function to fetch data from backend
def fetch_data(endpoint):
    try:
        url = f"{BACKEND_URL}/{endpoint}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error connecting to backend: {str(e)}")
        return None

# Home page with fullscreen hero section
def home_page():
    # Fullscreen hero section with just AuroraAlert - no box
    st.markdown("""
    <div class="fullscreen-hero">
        <div class="background-video">
            <img src="https://images.unsplash.com/photo-1583573636246-18cf414c6d34?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80" style="width:100%; height:100%; object-fit:cover;">
        </div>
        <!-- Title without box -->
        <h1 class="title-animation">AuroraAlert</h1>
        <div class="scroll-indicator">
            Scroll for more information
            <div class="arrow-down"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Content section appears after scrolling
    st.markdown("""
    <div class="content-section">
        <div class="card">
            <h2>About This System</h2>
            <p>AuroraAlert uses real-time solar data and machine learning to predict solar storms that can impact Earth's magnetosphere, potentially causing:</p>
            <ul>
                <li>Disruptions to satellite operations</li>
                <li>Power grid fluctuations and outages</li>
                <li>Communication system interference</li>
                <li>Beautiful aurora displays</li>
            </ul>
            <p>Our advanced ML model analyzes data from NOAA's Space Weather Prediction Center to provide timely alerts.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="card">
            <h3>Why Solar Storm Prediction Matters</h3>
            <p>Solar storms can cause billions in damage to infrastructure and potentially endanger astronauts. Early warnings allow:</p>
            <ul>
                <li>Protective measures for sensitive equipment</li>
                <li>Rerouting of polar flights</li>
                <li>Preparation of power grid operators</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="card">
            <h3>How AuroraAlert Works</h3>
            <p>Our system:</p>
            <ol>
                <li>Collects real-time solar wind and X-ray data</li>
                <li>Processes the data for our trained ML model</li>
                <li>Predicts solar storm probability</li>
                <li>Alerts users when risk levels increase</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)

def live_prediction_page():
    st.markdown('<div class="page-content">', unsafe_allow_html=True)
    st.markdown('<h1>Live Solar Storm Prediction</h1>', unsafe_allow_html=True)
    
    # Get data from backend
    solar_data = fetch_data("solar-data")
    prediction_data = fetch_data("predictions")
    summary_data = fetch_data("summary")
    
    if not solar_data or not prediction_data or not summary_data:
        st.error("Cannot connect to backend server. Please check if the backend is running.")
        st.stop()

    # NEW CODE: Check for medium or high risk conditions and show alert popup
    try:
        risk_prob = summary_data["max_probability"] * 100
        risk_level = summary_data["highest_risk"]["risk_level"]
        predicted_class = summary_data["highest_risk"]["predicted_class"]
        
        # Show alert popup for medium/high risk
        if risk_level.lower() in ["medium", "high"] and risk_prob > 10:
            # Use session state to avoid showing popup repeatedly
            if "alert_shown" not in st.session_state:
                st.session_state.alert_shown = False
                
            if not st.session_state.alert_shown:
                show_alert_popup(risk_level, risk_prob, predicted_class)
                st.session_state.alert_shown = True
                
                # Reset alert after 5 minutes to show again if conditions persist
                if "alert_reset_time" not in st.session_state:
                    st.session_state.alert_reset_time = datetime.now() + timedelta(minutes=5)
            
        # Check if we should reset the alert flag
        if "alert_reset_time" in st.session_state:
            if datetime.now() > st.session_state.alert_reset_time:
                st.session_state.alert_shown = False
                st.session_state.alert_reset_time = datetime.now() + timedelta(minutes=5)
    except Exception as e:
        # Silently fail if we can't show the alert
        pass
    # END NEW CODE

    # Display flexbox with current values
    st.markdown('<div class="flex-container">', unsafe_allow_html=True)
    
    # Solar wind speed
    try:
        solar_wind = solar_data["data"][-1]["speed"] if "speed" in solar_data["data"][-1] else solar_data["data"][-1].get("density", 0) * 10
        st.markdown(f"""
        <div class="flex-item">
            <h3>Solar Wind Speed</h3>
            <p style="font-size: 1.8rem;">{solar_wind:.1f} km/s</p>
        </div>
        """, unsafe_allow_html=True)
    except:
        st.markdown("""
        <div class="flex-item">
            <h3>Solar Wind Speed</h3>
            <p style="font-size: 1.8rem;">N/A</p>
        </div>
        """, unsafe_allow_html=True)
    
    # X-ray flux
    try:
        xray_flux = solar_data["data"][-1]["xray_flux_long"]
        st.markdown(f"""
        <div class="flex-item">
            <h3>X-ray Flux</h3>
            <p style="font-size: 1.8rem;">{xray_flux:.2e} W/m²</p>
        </div>
        """, unsafe_allow_html=True)
    except:
        st.markdown("""
        <div class="flex-item">
            <h3>X-ray Flux</h3>
            <p style="font-size: 1.8rem;">N/A</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Bz component
    try:
        bz = solar_data["data"][-1]["bz_gse_1"]
        st.markdown(f"""
        <div class="flex-item">
            <h3>Bz Component</h3>
            <p style="font-size: 1.8rem;">{bz:.1f} nT</p>
        </div>
        """, unsafe_allow_html=True)
    except:
        st.markdown("""
        <div class="flex-item">
            <h3>Bz Component</h3>
            <p style="font-size: 1.8rem;">N/A</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Current risk
    try:
        risk_prob = summary_data["max_probability"] * 100
        risk_level = summary_data["highest_risk"]["risk_level"]
        st.markdown(f"""
        <div class="flex-item">
            <h3>Current Risk</h3>
            <p style="font-size: 1.8rem;">{risk_level} ({risk_prob:.1f}%)</p>
        </div>
        """, unsafe_allow_html=True)
    except:
        st.markdown("""
        <div class="flex-item">
            <h3>Current Risk</h3>
            <p style="font-size: 1.8rem;">N/A</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Create time series data
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Time-series graphs
        try:
            # Prepare data
            times = [pd.to_datetime(item["time"]) for item in solar_data["data"]]
            
            # Solar wind speed
            try:
                wind_speeds = [item.get("speed", item.get("density", 0) * 10) for item in solar_data["data"]]
                fig1 = go.Figure()
                fig1.add_trace(go.Scatter(x=times, y=wind_speeds, mode='lines+markers', 
                                         line=dict(color='#1E325C', width=2),
                                         marker=dict(color='#FDC05D', size=6)))
                fig1.update_layout(
                    title="Solar Wind Speed (km/s)",
                    paper_bgcolor="#000000",
                    plot_bgcolor="#CABDBD",
                    font=dict(color="#268223"),
                    margin=dict(l=10, r=10, t=40, b=10),
                    height=250
                )
                st.plotly_chart(fig1, use_container_width=True)
            except:
                st.warning("Unable to plot solar wind data")
            
            # X-ray flux
            try:
                xray_values = [item["xray_flux_long"] for item in solar_data["data"]]
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(x=times, y=xray_values, mode='lines+markers',
                                         line=dict(color='#1E325C', width=2),
                                         marker=dict(color="#5BE893", size=6)))
                fig2.update_layout(
                    title="X-ray Flux (W/m²)",
                    paper_bgcolor='#000000',
                    plot_bgcolor='#CABDBD',
                    font=dict(color='#268223'),
                    margin=dict(l=10, r=10, t=40, b=10),
                    height=250,
                    yaxis_type="log"
                )
                st.plotly_chart(fig2, use_container_width=True)
            except:
                st.warning("Unable to plot X-ray flux data")
            
            # Bz component
            try:
                bz_values = [item["bz_gse_1"] for item in solar_data["data"]]
                fig3 = go.Figure()
                fig3.add_trace(go.Scatter(x=times, y=bz_values, mode='lines+markers',
                                         line=dict(color='#1E325C', width=2),
                                         marker=dict(color='#5BE893', size=6)))
                fig3.update_layout(
                    title="Bz Component (nT)",
                    paper_bgcolor='#000000',
                    plot_bgcolor='#CABDBD',
                    font=dict(color='#268223'),
                    margin=dict(l=10, r=10, t=40, b=10),
                    height=250
                )
                st.plotly_chart(fig3, use_container_width=True)
            except:
                st.warning("Unable to plot Bz component data")
            
            # Probability graph
            try:
                pred_times = [pd.to_datetime(item["time"]) for item in prediction_data["predictions"]]
                probabilities = [item["flare_probability"] * 100 for item in prediction_data["predictions"]]
                
                # Create color thresholds
                colors = ['#1E325C' if p < 10 else '#5BE893' if p < 30 else '#000000' for p in probabilities]
                
                fig4 = go.Figure()
                fig4.add_trace(go.Scatter(x=pred_times, y=probabilities, mode='lines+markers',
                                         line=dict(color='#1E325C', width=2),
                                         marker=dict(color=colors, size=8)))
                
                # Add threshold lines
                fig4.add_shape(type="line", x0=min(pred_times), x1=max(pred_times), y0=10, y1=10,
                              line=dict(color="#5BE893", width=2, dash="dash"))
                fig4.add_shape(type="line", x0=min(pred_times), x1=max(pred_times), y0=30, y1=30,
                              line=dict(color="#000000", width=2, dash="dash"))
                
                fig4.update_layout(
                    title="Solar Storm Probability (%)",
                    paper_bgcolor='#000000',
                    plot_bgcolor='#CABDBD',
                    font=dict(color='#268223'),
                    margin=dict(l=10, r=10, t=40, b=10),
                    height=250
                )
                st.plotly_chart(fig4, use_container_width=True)
            except Exception as e:
                st.warning(f"Unable to plot probability data: {e}")
        
        except Exception as e:
            st.error(f"Error creating graphs: {e}")
    
    with col2:
        # Risk assessment
        try:
            risk_level = summary_data["highest_risk"]["risk_level"]
            probability = summary_data["max_probability"] * 100
            
            if risk_level.lower() == "low":
                st.markdown(f"""
                <div class="risk-low">
                    <h2>Low Risk ({probability:.1f}%)</h2>
                    <p>Current solar activity is minimal. No significant solar storms expected in the next 24 hours.</p>
                    <p>Last updated: {summary_data["timestamp"]}</p>
                </div>
                """, unsafe_allow_html=True)
            elif risk_level.lower() == "medium":
                st.markdown(f"""
                <div class="risk-medium">
                    <h2>Medium Risk ({probability:.1f}%)</h2>
                    <p>Elevated solar activity detected. Minor to moderate solar storms possible in the next 24 hours.</p>
                    <p>Monitor for updates and consider precautionary measures for sensitive systems.</p>
                    <p>Last updated: {summary_data["timestamp"]}</p>
                </div>
                """, unsafe_allow_html=True)
            else:  # High
                st.markdown(f"""
                <div class="risk-high">
                    <h2>High Risk ({probability:.1f}%)</h2>
                    <p>⚠ ALERT: Significant solar activity detected. Strong solar storms likely in the next 24 hours.</p>
                    <p>Take immediate precautions for sensitive electronic systems and watch for aurora activity.</p>
                    <p>Last updated: {summary_data["timestamp"]}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Risk distribution
            st.markdown('<h3>Risk Distribution</h3>', unsafe_allow_html=True)
            try:
                risk_dist = summary_data["risk_distribution"]
                risk_labels = list(risk_dist.keys())
                risk_values = list(risk_dist.values())
                
                fig = go.Figure(data=[go.Pie(
                    labels=risk_labels, 
                    values=risk_values,
                    hole=.3,
                    marker_colors=['#1E325C', '#5BE893', '#000000']
                )])
                fig.update_layout(
                    paper_bgcolor='#000000',
                    plot_bgcolor='#D6D6D6',
                    font=dict(color='#268223'),
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=250
                )
                st.plotly_chart(fig, use_container_width=True)
            except:
                st.warning("Unable to display risk distribution")
            
            # Flare class distribution
            st.markdown('<h3>Predicted Flare Classes</h3>', unsafe_allow_html=True)
            try:
                flare_dist = summary_data["flare_class_distribution"]
                flare_labels = list(flare_dist.keys())
                flare_values = list(flare_dist.values())
                
                fig = go.Figure(data=[go.Bar(
                    x=flare_labels,
                    y=flare_values,
                    marker_color='#1E325C'
                )])
                fig.update_layout(
                    paper_bgcolor='#000000',
                    plot_bgcolor='#D6D6D6',
                    font=dict(color='#268223'),
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=250
                )
                st.plotly_chart(fig, use_container_width=True)
            except:
                st.warning("Unable to display flare class distribution")
            
        except Exception as e:
            st.error(f"Error displaying risk assessment: {e}")
    
    # Recent data table
    st.markdown('<h3>Recent Solar Data</h3>', unsafe_allow_html=True)
    try:
        # Combine solar data with predictions
        recent_data = []
        for i in range(min(5, len(solar_data["data"]))):
            item = solar_data["data"][-(i+1)]
            pred = prediction_data["predictions"][-(i+1)]
            
            recent_data.append({
                "Time": pd.to_datetime(item["time"]).strftime("%Y-%m-%d %H:%M"),
                "Solar Wind": f"{item.get('speed', item.get('density', 0) * 10):.1f} km/s",
                "X-ray Flux": f"{item['xray_flux_long']:.2e} W/m²",
                "Bz": f"{item['bz_gse_1']:.1f} nT",
                "Probability": f"{pred['flare_probability'] * 100:.1f}%",
                "Risk Level": pred["risk_level"]
            })
        
        df = pd.DataFrame(recent_data)
        st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.warning(f"Unable to display recent data: {e}")
    
    # Auto-refresh option
    col1, col2 = st.columns(2)
    with col1:
        auto_refresh = st.checkbox("Auto-refresh data", value=True)
    with col2:
        refresh_interval = st.slider("Refresh interval (seconds)", 30, 300, 60)
    
    if auto_refresh:
        # Add JavaScript for auto-refresh
        st.markdown(f"""
        <script>
            setTimeout(function() {{
                window.location.reload();
            }}, {refresh_interval * 1000});
        </script>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Manual prediction page
def manual_prediction_page():
    st.markdown('<div class="page-content">', unsafe_allow_html=True)
    st.markdown('<h1>Manual Solar Storm Prediction</h1>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<h3>Input Parameters</h3>', unsafe_allow_html=True)
        
        solar_wind = st.slider("Solar Wind Speed (km/s)", 250.0, 800.0, 400.0)
        xray_flux = st.slider(
                            "X-ray Flux (W/m²)",
                             min_value=1e-8,
                             max_value=1e-3,
                             value=1e-6,
                             step=1e-7,
                             format="%.2e"
                             )
        bz = st.slider("Bz Component (nT)", -25.0, 25.0, 0.0)
        bt = st.slider("Total Magnetic Field (nT)", 0.0, 40.0, 5.0)
        proton_flux = st.slider("Proton Flux (pfu)", 0.0, 1000.0, 10.0)
        
        predict_button = st.button("Predict Solar Storm Risk")
    
    with col2:
        st.markdown('<h3>Solar Flare Animation</h3>', unsafe_allow_html=True)

        try:
            # Load and encode video
            video_file = open("static/solar_activity.mp4", "rb")
            video_bytes = video_file.read()
            base64_video = base64.b64encode(video_bytes).decode("utf-8")

            st.markdown(
                f"""
                <video autoplay loop muted playsinline style="width:100%; border-radius:12px;">
                    <source src="data:video/mp4;base64,{base64_video}" type="video/mp4">
                    Your browser does not support the video tag.
                </video>
                """,
                unsafe_allow_html=True,
            )
        except Exception as e:
            # Fallback to online image if video file can't be loaded
            st.image("https://sdo.gsfc.nasa.gov/assets/img/latest/latest_1024_0171.jpg", 
                    caption="Latest solar image from NASA SDO")
            st.warning(f"Could not load local video file. Using online image instead.")

    # Display prediction results when button is clicked
    if predict_button:
        with st.spinner("Calculating prediction..."):
            # Simple rule-based prediction for demonstration
            probability = 0.05  # Base probability
            
            # Solar wind effect (higher speed = higher probability)
            if solar_wind > 500:
                probability += (solar_wind - 500) / 1000
            
            # X-ray flux effect (higher flux = higher probability)
            if xray_flux > 1e-6:
                probability += 0.1
            if xray_flux > 1e-5:
                probability += 0.2
            if xray_flux > 1e-4:
                probability += 0.3
                
            # Bz effect (more negative = higher probability)
            if bz < 0:
                probability += abs(bz) / 100
                
            # Bt effect
            probability += bt / 200
            
            # Proton flux effect
            probability += proton_flux / 5000
            
            # Cap probability at 0.95
            probability = min(probability, 0.95)
            
            # Determine risk level
            if probability < 0.1:
                risk_level = "Low"
                risk_class = "risk-low"
            elif probability < 0.3:
                risk_level = "Medium"
                risk_class = "risk-medium"
            else:
                risk_level = "High"
                risk_class = "risk-high"
            
            # Determine flare class
            if probability < 0.1:
                flare_class = "A/B"
            elif probability < 0.3:
                flare_class = "C"
            else:
                flare_class = "M/X"
            
            # Display results
            st.markdown(f"""
            <div class="{risk_class}">
                <h2>{risk_level} Risk ({probability*100:.1f}%)</h2>
                <p>Based on your input parameters, our model predicts a {probability*100:.1f}% probability of a solar storm.</p>
                <p>Predicted flare class: {flare_class}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # NEW CODE: Show popup alert for medium or high risk
            if risk_level.lower() in ["medium", "high"] and probability*100 >= 10:
                show_alert_popup(risk_level, probability*100, flare_class)
            # END NEW CODE
            
            # Send email alert if risk is medium or high
            if risk_level.lower() in ["medium", "high"]:
                send_bulk_email(risk_level, probability * 100)
                st.success("Email alerts sent to subscribers for this manual prediction.")
            
            # Explanation
            st.markdown("""
            <div class="info-box">
                <h3>Prediction Explanation</h3>
                <p>The prediction is based on a combination of factors:</p>
                <ul>
                    <li>Solar wind speed (higher speeds increase risk)</li>
                    <li>X-ray flux (higher flux indicates increased solar activity)</li>
                    <li>Bz component (negative values increase risk due to magnetic reconnection)</li>
                    <li>Magnetic field strength (higher values indicate more complex activity)</li>
                    <li>Proton flux (elevated levels indicate energetic events)</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Subscribe page
def subscribe_page():
    st.markdown('<div class="page-content">', unsafe_allow_html=True)
    st.markdown('<h1>Subscribe to Solar Storm Alerts</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
        <h3>Stay Informed About Solar Storms</h3>
        <p>Subscribe to receive email alerts when our system detects medium or high risk solar storm conditions.</p>
        <p>We'll send you timely notifications so you can:</p>
        <ul>
            <li>Protect sensitive electronic equipment</li>
            <li>Plan for potential communication disruptions</li>
            <li>Know when to look for aurora displays</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Email subscription form
    email = st.text_input("Enter your email address:")
    
    if st.button("Subscribe"):
        if email and "@" in email and "." in email:
            # Create mails.csv if it doesn't exist
            if not os.path.exists("mails.csv"):
                df = pd.DataFrame(columns=["email", "subscription_date"])
                df.to_csv("mails.csv", index=False)
            
            # Check if email already exists
            df = pd.read_csv("mails.csv")
            if email in df["email"].values:
                st.warning("This email is already subscribed!")
            else:
                # Add new email
                new_row = pd.DataFrame({
                    "email": [email],
                    "subscription_date": [datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
                })
                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv("mails.csv", index=False)
                
                st.success("Thank you for subscribing! You'll receive alerts when solar storm risk is elevated.")
        else:
            st.error("Please enter a valid email address!")
    
    # Email privacy policy
    st.markdown("""
    <div class="card">
        <h3>Email Privacy Policy</h3>
        <p>We respect your privacy:</p>
        <ul>
            <li>Your email will only be used for solar storm alerts</li>
            <li>We will never share your information with third parties</li>
            <li>You can unsubscribe at any time</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Send email alerts
def send_bulk_email(risk_level, probability):
    if os.path.exists("mails.csv"):
        df = pd.read_csv("mails.csv")
        recipients = df['email'].dropna().tolist()
        subject = f"AuroraAlert - Solar Storm {risk_level} Risk Warning"
        
        body = f"""
        <p>⚠ Aurora Alert!</p>
        <p>Our model predicts a <strong>{risk_level.lower()}</strong> risk of solar storm with a probability of {probability:.2f}%.</p>
        <p>Please take necessary precautions.</p>
        <p>Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
        <p>For more details, visit our dashboard.</p>
        """

        try:
            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(EMAIL, APP_PASSWORD)

            for recipient in recipients:
                time.sleep(1)
                msg = MIMEMultipart("alternative")
                msg["From"] = EMAIL
                msg["To"] = recipient
                msg["Subject"] = subject
                msg.attach(MIMEText(body, "html"))
                server.sendmail(EMAIL, recipient, msg.as_string())

            server.quit()
            return True
        except Exception as e:
            st.error(f"Error sending emails: {e}")
            return False
    else:
        st.warning("No email subscribers found.")
        return False

# Main function
def main():
    # Set page config
    st.set_page_config(
        page_title="AuroraAlert - Solar Storm Prediction",
        page_icon="☀",
        layout="wide"
    )
    
    # Apply custom CSS
    local_css()
    
    # Get query params for navigation
    query_params = st.experimental_get_query_params()
    page = query_params.get("page", ["home"])[0].lower()
    
    # Add navigation
    add_navigation(page)
    
    # Route to the correct page
    if page == "live_prediction":
        live_prediction_page()
    elif page == "manual_prediction":
        manual_prediction_page()
    elif page == "subscribe":
        subscribe_page()
    else:  # Default to home
        home_page()
    
    # Add footer
    add_footer()
    
    # Check if alerts should be sent
    if page == "live_prediction":
        # Get summary data
        summary_data = fetch_data("summary")
        if summary_data and "max_probability" in summary_data:
            risk_prob = summary_data["max_probability"]
            risk_level = summary_data["highest_risk"]["risk_level"]
            
            # Send alerts for medium or high risk
            if risk_level.lower() in ["medium", "high"] and risk_prob > 0.2:
                # Use st.session_state to avoid sending alerts repeatedly
                if "last_alert_time" not in st.session_state:
                    st.session_state.last_alert_time = datetime.now() - timedelta(hours=1)
                
                # Only send alerts every 30 minutes
                if datetime.now() - st.session_state.last_alert_time > timedelta(minutes=30):
                    if send_bulk_email(risk_level, risk_prob * 100):
                        st.session_state.last_alert_time = datetime.now()

# Run the app
if __name__ == "__main__":
    # Print startup information
    print(f"Current Date and Time (UTC - YYYY-MM-DD HH:MM:SS formatted): 2025-08-25 10:12:03")
    print(f"Current User's Login: soumomo")
    main()