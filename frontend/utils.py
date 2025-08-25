"""
Utility functions for the AuroraAlert frontend.
"""
import streamlit as st

def apply_custom_css():
    """Apply custom CSS styling to the Streamlit app."""
    st.markdown("""
    <style>
    /* Main dashboard styling */
    .header-section {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .header-row {
        display: flex;
        justify-content: space-between;
    }
    
    .header-item {
        text-align: center;
        flex: 1;
    }
    
    .header-label {
        font-size: 1rem;
        color: #555;
        margin-bottom: 8px;
    }
    
    .header-value {
        font-size: 1.8rem;
        font-weight: bold;
    }
    
    /* Risk level styling */
    .risk-high {
        color: #ff4b4b;
        font-weight: bold;
    }
    
    .risk-medium {
        color: #ff9d45;
        font-weight: bold;
    }
    
    .risk-low {
        color: #37b067;
        font-weight: bold;
    }
    
    /* Auto-refresh timer */
    .refresh-timer {
        position: fixed;
        bottom: 20px;
        right: 20px;
        background-color: rgba(0, 0, 0, 0.7);
        color: white;
        padding: 10px 15px;
        border-radius: 5px;
        font-size: 0.9rem;
    }
    
    /* Make the charts more responsive */
    [data-testid="stChart"] {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

def add_auto_refresh_js(time_value, unit="minutes"):
    """
    Add JavaScript for auto-refreshing the page.
    
    Args:
        time_value (int): Time value for refresh
        unit (str): Either "seconds" or "minutes"
    """
    # Convert to milliseconds
    if unit == "minutes":
        milliseconds = time_value * 60 * 1000
    else:  # seconds
        milliseconds = time_value * 1000
    
    # JavaScript for auto-refresh
    js = f"""
    <script>
        // Set a timer to refresh the page
        setTimeout(function() {{
            window.location.reload();
        }}, {milliseconds});
    </script>
    """
    
    # Inject JavaScript
    st.markdown(js, unsafe_allow_html=True)