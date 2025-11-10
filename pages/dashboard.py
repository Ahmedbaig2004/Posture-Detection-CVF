import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from modules.database import get_all_sessions, get_session_stats
import json

def render_dashboard():
    st.title("Presentation Confidence Dashboard")
    
    # Get data
    sessions_df = get_all_sessions()
    stats_df = get_session_stats()
    
    if len(sessions_df) == 0:
        st.info("No presentation sessions recorded yet. Start a presentation to see results!")
        return
    
    # Display statistics
    st.subheader("Overall Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    stats = stats_df.iloc[0] if len(stats_df) > 0 else {}
    
    col1.metric("Total Sessions", stats.get('total_sessions', 0))
    col2.metric("Avg Confidence", f"{stats.get('avg_confidence', 0):.1f}")
    col3.metric("Avg Posture", f"{stats.get('avg_posture', 0):.1f}")
    col4.metric("Total Time (mins)", f"{stats.get('total_minutes', 0):.1f}")
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["Confidence Trend", "Component Breakdown", "Session History"])
    
    with tab1:
        # Confidence score trend
        sessions_df['session_date'] = pd.to_datetime(sessions_df['session_date'])
        sessions_df = sessions_df.sort_values('session_date')
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=sessions_df['session_date'],
            y=sessions_df['confidence_score'],
            mode='lines+markers',
            name='Confidence Score',
            line=dict(color='#1f77b4', width=2),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title="Confidence Score Trend",
            xaxis_title="Date",
            yaxis_title="Confidence Score (0-100)",
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Component scores breakdown
        latest_session = sessions_df.iloc[0]
        
        components = {
            'Posture': latest_session['posture_score'],
            'Head Position': latest_session['head_position_score']
        }
        
        fig = go.Figure(data=[
            go.Bar(x=list(components.keys()), y=list(components.values()),
                   marker_color=['#00CC96', '#FFA15A'])
        ])
        
        fig.update_layout(
            title="Latest Session - Component Scores",
            yaxis_title="Score (0-100)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # Session history table
        st.subheader("Session History")
        display_df = sessions_df[[
            'session_date', 'duration_seconds', 'confidence_score',
            'posture_score', 'head_position_score'
        ]].copy()
        
        display_df.columns = [
            'Date', 'Duration (s)', 'Confidence', 'Posture', 'Head Position'
        ]
        
        st.dataframe(display_df, use_container_width=True)
        
        # Detailed feedback
        st.subheader("Latest Session Feedback")
        st.info(latest_session['feedback'])
