import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

def plot_flare_probability(data):
    base = alt.Chart(data).encode(
        x=alt.X('time:T', title='Time')
    )
    
    line = base.mark_line().encode(
        y=alt.Y('flare_probability:Q', title='Flare Probability', scale=alt.Scale(domain=[0, 1])),
        color=alt.value('#1f77b4')
    )
    
    high_threshold = base.mark_rule(strokeDash=[12, 6], stroke='red').encode(
        y=alt.datum(0.3),
        tooltip=['High Risk Threshold:N']
    )
    
    medium_threshold = base.mark_rule(strokeDash=[12, 6], stroke='orange').encode(
        y=alt.datum(0.1),
        tooltip=['Medium Risk Threshold:N']
    )
    
    area = base.mark_area(opacity=0.3, color='#1f77b4').encode(
        y=alt.Y('flare_probability:Q')
    )
    
    chart = (area + line + high_threshold + medium_threshold).properties(
        height=300
    ).interactive()
    
    return chart

def plot_solar_data(data, x_col, y_col, title, color='blue', use_log_scale=False):
    y_scale = alt.Scale(type='log') if use_log_scale else alt.Scale()
    
    chart = alt.Chart(data).mark_line().encode(
        x=alt.X(f'{x_col}:T', title='Time'),
        y=alt.Y(f'{y_col}:Q', title=title, scale=y_scale),
        tooltip=[f'{x_col}:T', f'{y_col}:Q']
    ).properties(
        height=250
    ).configure_line(
        color=color
    ).interactive()
    
    return chart

def plot_risk_distribution(risk_data):
    df = pd.DataFrame({
        'Risk Level': list(risk_data.keys()),
        'Count': list(risk_data.values())
    })
    
    domain = ['Low', 'Medium', 'High']
    range_ = ['green', 'orange', 'red']
    
    chart = alt.Chart(df).mark_arc().encode(
        theta=alt.Theta(field="Count", type="quantitative"),
        color=alt.Color('Risk Level:N', scale=alt.Scale(domain=domain, range=range_)),
        tooltip=['Risk Level:N', 'Count:Q']
    ).properties(
        height=250,
        width=250
    )
    
    return chart
