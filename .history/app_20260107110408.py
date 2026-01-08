"""
Quiz Hub - Main Application
A simple live quiz web app with CSV upload and shareable links.
"""

import streamlit as st
import os
from urllib.parse import urlencode

from ui_admin import render_admin, check_admin_password
from ui_quiz import render_quiz
from db import QuizDB

# ========== PAGE CONFIG ==========
st.set_page_config(
    page_title="Quiz Hub",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========== CUSTOM CSS ==========
st.markdown("""
<style>
    /* Main container */
    .main {
        padding: 2rem;
    }
    
    /* Header styling */
    h1 {
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    /* Button styling */
    .stButton > button {
        border-radius: 0.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    /* Cards/Containers */
    .stContainer {
        border-radius: 0.5rem;
        padding: 1rem;
    }
    
    /* Mobile responsive */
    @media (max-width: 768px) {
        .main {
            padding: 1rem;
        }
        h1 {
            font-size: 1.5rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# ========== SESSION STATE INIT ==========
if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

if "base_url" not in st.session_state:
    # Try to get base URL from environment or use default
    st.session_state.base_url = os.getenv("BASE_URL", "http://localhost:8501")

# ========== MAIN ROUTING ==========
def main():
    # Check if quiz slug is in query params
    query_params = st.query_params
    quiz_slug = query_params.get("quiz")
    
    # If quiz slug is in URL, show quiz view
    if quiz_slug:
        st.title("🎯 Quiz Hub")
        render_quiz(quiz_slug)
        return
    
    # Check if admin path is requested
    admin_mode = query_params.get("admin") or query_params.get("mode") == "admin"
    
    # Sidebar navigation
    st.sidebar.title("🎯 Quiz Hub")
    
    if not st.session_state.admin_authenticated:
        mode = st.sidebar.radio("Select:", ["Take Quiz", "Admin Area"])
    else:
        mode = "Admin Area"
    
    # ========== HOME / TAKE QUIZ ==========
    if mode == "Take Quiz":
        st.title("🎯 Quiz Hub")
        st.write("Welcome to Quiz Hub! Start a quiz by entering the quiz code below.")
        
        st.divider()
        
        st.subheader("Enter Quiz Code")
        entered_slug = st.text_input("Quiz Code:", placeholder="e.g., python-basics")
        
        if st.button("Start Quiz", use_container_width=True, type="primary"):
            if entered_slug.strip():
                # Update query params to show quiz
                st.query_params["quiz"] = entered_slug.strip()
                st.rerun()
            else:
                st.error("Please enter a quiz code.")
        
        st.divider()
        st.info("📌 Don't have a quiz code? Ask your instructor or quiz creator!")
    
    # ========== ADMIN AREA ==========
    elif mode == "Admin Area":
        if check_admin_password():
            render_admin()


if __name__ == "__main__":
    main()
