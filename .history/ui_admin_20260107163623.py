"""
Admin UI module for Quiz Hub.
Handles admin operations: upload CSV, create quiz, manage quizzes.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from quiz_service import QuizService, CSVParseError
from db import QuizDB


def render_admin():
    """Render the admin dashboard."""
    st.title("📊 Admin Dashboard")
    
    service = QuizService()
    db = QuizDB()
    
    # Tabs for different admin functions
    tab1, tab2 = st.tabs(["Create Quiz", "Manage Quizzes"])
    
    # ========== TAB 1: CREATE QUIZ ==========
    with tab1:
        st.header("Create New Quiz")
        
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Quiz Title *", placeholder="e.g., Python Basics")
        with col2:
            description = st.text_area("Description (optional)", placeholder="Optional quiz description", height=80)
        
        st.subheader("Upload CSV")
        st.markdown("""
        CSV must have columns: **Question**, **Option A**, **Option B**, **Option C**, **Option D**, **Correct Answer**
        - Correct Answer: must be exactly A, B, C, or D
        - Optional column: **Explanation**
        """)
        
        uploaded_file = st.file_uploader("Choose CSV file", type=["csv"])
        
        if st.button("Create Quiz", key="create_quiz_btn", use_container_width=True):
            if not title.strip():
                st.error("❌ Quiz title is required.")
            elif not uploaded_file:
                st.error("❌ Please upload a CSV file.")
            else:
                try:
                    # Read CSV content
                    csv_content = uploaded_file.read().decode("utf-8")
                    
                    # Create quiz
                    with st.spinner("Creating quiz..."):
                        result = service.create_quiz_from_csv(
                            title=title.strip(),
                            description=description.strip(),
                            csv_content=csv_content
                        )
                    
                    st.success(f"✅ Quiz created successfully! ({result['question_count']} questions)")
                    st.balloons()
                    
                    # Show the quiz slug and shareable link
                    quiz_slug = result["slug"]
                    shareable_url = f"{st.session_state.get('base_url', 'http://localhost:8501')}?quiz={quiz_slug}"
                    
                    st.info(f"**Quiz slug:** `{quiz_slug}`")
                    st.code(shareable_url, language="text")
                    st.button("📋 Copy Link", key=f"copy_link_{quiz_slug}", on_click=lambda: st.session_state.update({"last_copied": shareable_url}))
                    
                except CSVParseError as e:
                    st.error(f"❌ CSV Error: {e}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    # ========== TAB 2: MANAGE QUIZZES ==========
    with tab2:
        st.header("Manage Quizzes")
        
        quizzes = db.get_quizzes()
        
        if not quizzes:
            st.info("No quizzes yet. Create one in the 'Create Quiz' tab!")
        else:
            for quiz in quizzes:
                with st.container(border=True):
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.subheader(quiz["title"])
                        if quiz["description"]:
                            st.write(quiz["description"])
                        
                        # Quiz info
                        questions = db.get_questions_by_quiz(quiz["id"])
                        stats = db.get_quiz_stats(quiz["id"])
                        
                        info_cols = st.columns(4)
                        with info_cols[0]:
                            st.metric("Questions", len(questions))
                        with info_cols[1]:
                            st.metric("Submissions", stats["total_submissions"])
                        with info_cols[2]:
                            st.metric("Avg Score", f"{stats['avg_percentage']:.1f}%")
                        with info_cols[3]:
                            created_date = quiz.get("created_at", "")[:10]
                            st.write(f"📅 {created_date}")
                    
                    with col2:
                        # Publish toggle
                        new_published_state = st.toggle(
                            "Published",
                            value=quiz.get("is_published", True),
                            key=f"toggle_{quiz['id']}"
                        )
                        if new_published_state != quiz.get("is_published", True):
                            db.update_quiz(quiz["id"], is_published=new_published_state)
                            st.rerun()
                    
                    with col3:
                        st.write("")  # spacing
                    
                    # Action buttons
                    action_cols = st.columns(4)
                    with action_cols[0]:
                        if st.button("🔗 Copy Link", key=f"copy_{quiz['id']}", use_container_width=True):
                            shareable_url = f"{st.session_state.get('base_url', 'http://localhost:8501')}?quiz={quiz['slug']}"
                            st.session_state["copied_url"] = shareable_url
                            st.success("Copied to clipboard!")
                    
                    with action_cols[1]:
                        if st.button("👁️ Preview", key=f"preview_{quiz['id']}", use_container_width=True):
                            st.session_state["preview_quiz_id"] = quiz["id"]
                    
                    with action_cols[2]:
                        if st.button("📊 Stats", key=f"stats_{quiz['id']}", use_container_width=True):
                            st.session_state["stats_quiz_id"] = quiz["id"]
                    
                    with action_cols[3]:
                        if st.button("🗑️ Delete", key=f"delete_{quiz['id']}", use_container_width=True):
                            st.session_state["delete_quiz_id"] = quiz["id"]
                    
                    # Preview modal
                    if st.session_state.get("preview_quiz_id") == quiz["id"]:
                        st.subheader("Quiz Preview (Read-Only)")
                        questions = db.get_questions_by_quiz(quiz["id"])
                        for i, q in enumerate(questions, 1):
                            st.write(f"**Q{i}: {q['question_text']}**")
                            st.write(f"- A: {q['option_a']}")
                            st.write(f"- B: {q['option_b']}")
                            st.write(f"- C: {q['option_c']}")
                            st.write(f"- D: {q['option_d']}")
                            st.write(f"✓ Correct: {q['correct_option']}")
                            if q.get("explanation"):
                                st.write(f"📝 Explanation: {q['explanation']}")
                            st.divider()
                        
                        if st.button("Close Preview", key=f"close_preview_{quiz['id']}"):
                            st.session_state.pop("preview_quiz_id", None)
                            st.rerun()
                    
                    # Stats modal
                    if st.session_state.get("stats_quiz_id") == quiz["id"]:
                        st.subheader("Submission Stats")
                        submissions = db.get_submissions_by_quiz(quiz["id"])
                        
                        if submissions:
                            stats_df = pd.DataFrame([
                                {
                                    "Date": s["submitted_at"][:16],
                                    "Score": f"{s['score']}/{s['total_questions']}",
                                    "Percentage": f"{s['percentage']:.1f}%"
                                }
                                for s in submissions
                            ])
                            st.dataframe(stats_df, use_container_width=True)
                        else:
                            st.info("No submissions yet.")
                        
                        if st.button("Close Stats", key=f"close_stats_{quiz['id']}"):
                            st.session_state.pop("stats_quiz_id", None)
                            st.rerun()
                    
                    # Delete confirmation
                    if st.session_state.get("delete_quiz_id") == quiz["id"]:
                        st.warning(f"⚠️ Are you sure you want to delete '{quiz['title']}'? This cannot be undone.")
                        del_col1, del_col2 = st.columns(2)
                        with del_col1:
                            if st.button("Yes, Delete", key=f"confirm_delete_{quiz['id']}", use_container_width=True):
                                db.delete_quiz(quiz["id"])
                                st.session_state.pop("delete_quiz_id", None)
                                st.success("Quiz deleted!")
                                st.rerun()
                        with del_col2:
                            if st.button("Cancel", key=f"cancel_delete_{quiz['id']}", use_container_width=True):
                                st.session_state.pop("delete_quiz_id", None)
                                st.rerun()
                    
                    st.divider()


def check_admin_password() -> bool:
    """Check if user is authenticated as admin."""
    import os
    
    # Get admin password from environment or Streamlit secrets
    admin_password = os.getenv("ADMIN_PASSWORD")
    if not admin_password:
        try:
            admin_password = st.secrets.get("admin_password")
        except:
            admin_password = "admin123"  # Fallback (CHANGE IN PRODUCTION)
    
    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False
    
    if not st.session_state.admin_authenticated:
        st.warning("🔐 Admin Access Required")
        entered_password = st.text_input("Enter Admin Password:", type="password")
        if entered_password:
            if entered_password == admin_password:
                st.session_state.admin_authenticated = True
                st.success("Authentication successful!")
                st.rerun()
            else:
                st.error("❌ Incorrect password.")
        return False
    
    # Show logout button
    if st.button("🚪 Logout"):
        st.session_state.admin_authenticated = False
        st.rerun()
    
    return True
