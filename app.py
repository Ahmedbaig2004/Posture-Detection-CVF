import streamlit as st
import cv2
import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path
import sys

# Add modules to path
sys.path.append(str(Path(__file__).parent))

from modules.database import init_db

# Page config
st.set_page_config(page_title="Presentation Confidence Dashboard", layout="wide")

# Initialize database
init_db()

# Initialize session state
if "page" not in st.session_state:
    st.session_state.page = "home"
if "session_data" not in st.session_state:
    st.session_state.session_data = None

# Sidebar navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Select Page", ["Start Presentation", "Dashboard"])
st.session_state.page = page

# Main content
if st.session_state.page == "Start Presentation":
    from pages.presentation import render_presentation
    render_presentation()
elif st.session_state.page == "Dashboard":
    from pages.dashboard import render_dashboard
    render_dashboard()
