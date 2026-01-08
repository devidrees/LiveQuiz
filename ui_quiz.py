"""
Quiz UI module for Quiz Hub.
Handles participant quiz taking and submission.
"""

import streamlit as st
from quiz_service import QuizService
from db import QuizDB


def render_quiz(quiz_slug: str):
    """Render quiz for participant."""
    service = QuizService()
    db = QuizDB()
    
    # Get quiz and questions
    quiz, questions = service.get_quiz_for_participant(quiz_slug)
    
    if not quiz or not questions:
        st.error("❌ Quiz not found or not available.")
        st.info("The quiz may have been deleted or unpublished.")
        return
    
    # Initialize session state for answers
    if "quiz_answers" not in st.session_state:
        st.session_state.quiz_answers = {}
    
    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False
    
    # Header
    st.title(quiz["title"])
    if quiz.get("description"):
        st.write(quiz["description"])
    
    # Progress indicator
    answered_count = len([v for v in st.session_state.quiz_answers.values() if v])
    st.progress(answered_count / len(questions), text=f"{answered_count}/{len(questions)} answered")
    
    # If not submitted, show questions
    if not st.session_state.quiz_submitted:
        st.divider()
        
        for i, question in enumerate(questions, 1):
            question_id = question["id"]
            
            with st.container(border=True):
                st.write(f"**Question {i}/{len(questions)}**")
                st.write(f"### {question['question_text']}")
                
                # Radio buttons for options
                options = {
                    "A": question["option_a"],
                    "B": question["option_b"],
                    "C": question["option_c"],
                    "D": question["option_d"]
                }
                
                selected = st.radio(
                    "Select an answer:",
                    options=list(options.keys()),
                    format_func=lambda x: f"{x}: {options[x]}",
                    key=f"q_{question_id}",
                    index=None
                )
                
                # Store answer in session state
                if selected:
                    st.session_state.quiz_answers[question_id] = selected
                elif question_id in st.session_state.quiz_answers:
                    del st.session_state.quiz_answers[question_id]
        
        st.divider()
        
        # Submit button (enabled only if all answered)
        all_answered = len(st.session_state.quiz_answers) == len(questions)
        
        if not all_answered:
            st.warning("⚠️ Please answer all questions before submitting.")
        
        if st.button("Submit Quiz", disabled=not all_answered, use_container_width=True, type="primary"):
            # Submit quiz
            score, total, percentage, message, detailed_results = service.submit_quiz(
                quiz["id"],
                st.session_state.quiz_answers
            )
            
            st.session_state.quiz_submitted = True
            st.session_state.quiz_score = score
            st.session_state.quiz_total = total
            st.session_state.quiz_percentage = percentage
            st.session_state.quiz_message = message
            st.session_state.quiz_details = detailed_results
            
            st.rerun()
    
    # If submitted, show results
    else:
        st.divider()
        st.success("✅ Quiz submitted!")
        
        score = st.session_state.quiz_score
        total = st.session_state.quiz_total
        percentage = st.session_state.quiz_percentage
        message = st.session_state.quiz_message
        details = st.session_state.quiz_details
        
        # Score display
        st.write("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Score", f"{score}/{total}")
        with col2:
            st.metric("Percentage", f"{percentage:.1f}%")
        with col3:
            st.write("")  # spacing
        
        # Performance message
        st.write("---")
        st.write(f"## {message}")
        st.write("---")
        
        # Detailed results
        st.subheader("Review Your Answers")
        
        for i, result in enumerate(details, 1):
            with st.container(border=True):
                status_icon = "✅" if result["is_correct"] else "❌"
                st.write(f"**Q{i}: {status_icon} {result['question_text']}**")
                
                st.write(f"Your answer: **{result['selected']}**")
                if result['selected'] != "Not answered":
                    selected_option_key = f"option_{result['selected'].lower()}"
                    st.write(f"- {result['selected']}: {result[selected_option_key]}")
                
                if not result["is_correct"]:
                    st.write(f"Correct answer: **{result['correct']}**")
                    correct_option_key = f"option_{result['correct'].lower()}"
                    st.write(f"- {result['correct']}: {result[correct_option_key]}")
                
                if result.get("explanation"):
                    st.info(f"📝 {result['explanation']}")
        
        st.divider()
        
        # Return to home button
        if st.button("← Back to Home", use_container_width=True):
            st.session_state.quiz_submitted = False
            st.session_state.quiz_answers = {}
            for key in list(st.session_state.keys()):
                if key.startswith("q_"):
                    del st.session_state[key]
            st.rerun()
