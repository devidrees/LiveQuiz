"""
Database module for Quiz Hub.
Handles all Supabase interactions.
"""

import os
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from supabase import create_client, Client

# Initialize Supabase client
def get_supabase_client() -> Client:
    """Get or create Supabase client."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    
    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY environment variables not set")
    
    return create_client(url, key)


class QuizDB:
    """Database operations for Quiz Hub."""
    
    def __init__(self):
        self.client = get_supabase_client()
    
    # ============ QUIZZES ============
    
    def create_quiz(self, title: str, description: str, slug: str) -> Dict[str, Any]:
        """Create a new quiz."""
        quiz_id = str(uuid.uuid4())
        response = self.client.table("quizzes").insert({
            "id": quiz_id,
            "slug": slug,
            "title": title,
            "description": description,
            "created_at": datetime.utcnow().isoformat(),
            "is_published": True
        }).execute()
        return response.data[0] if response.data else None
    
    def get_quizzes(self) -> List[Dict[str, Any]]:
        """Get all quizzes ordered by created_at DESC."""
        response = self.client.table("quizzes")\
            .select("*")\
            .order("created_at", desc=True)\
            .execute()
        return response.data or []
    
    def get_quiz_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        """Get quiz by slug."""
        response = self.client.table("quizzes")\
            .select("*")\
            .eq("slug", slug)\
            .execute()
        return response.data[0] if response.data else None
    
    def get_quiz_by_id(self, quiz_id: str) -> Optional[Dict[str, Any]]:
        """Get quiz by ID."""
        response = self.client.table("quizzes")\
            .select("*")\
            .eq("id", quiz_id)\
            .execute()
        return response.data[0] if response.data else None
    
    def update_quiz(self, quiz_id: str, **kwargs) -> Dict[str, Any]:
        """Update quiz fields."""
        response = self.client.table("quizzes")\
            .update(kwargs)\
            .eq("id", quiz_id)\
            .execute()
        return response.data[0] if response.data else None
    
    def delete_quiz(self, quiz_id: str) -> None:
        """Delete quiz and cascade (questions + submissions)."""
        # Delete submissions for this quiz
        self.client.table("submissions").delete().eq("quiz_id", quiz_id).execute()
        # Delete questions for this quiz
        self.client.table("questions").delete().eq("quiz_id", quiz_id).execute()
        # Delete quiz
        self.client.table("quizzes").delete().eq("id", quiz_id).execute()
    
    def is_slug_unique(self, slug: str) -> bool:
        """Check if slug is unique."""
        response = self.client.table("quizzes")\
            .select("id")\
            .eq("slug", slug)\
            .execute()
        return len(response.data) == 0
    
    # ============ QUESTIONS ============
    
    def create_question(self, quiz_id: str, question_text: str, 
                       option_a: str, option_b: str, option_c: str, option_d: str,
                       correct_option: str, explanation: str = "") -> Dict[str, Any]:
        """Create a question for a quiz."""
        question_id = str(uuid.uuid4())
        response = self.client.table("questions").insert({
            "id": question_id,
            "quiz_id": quiz_id,
            "question_text": question_text,
            "option_a": option_a,
            "option_b": option_b,
            "option_c": option_c,
            "option_d": option_d,
            "correct_option": correct_option,
            "explanation": explanation
        }).execute()
        return response.data[0] if response.data else None
    
    def get_questions_by_quiz(self, quiz_id: str) -> List[Dict[str, Any]]:
        """Get all questions for a quiz."""
        response = self.client.table("questions")\
            .select("*")\
            .eq("quiz_id", quiz_id)\
            .order("id")\
            .execute()
        return response.data or []
    
    def get_question(self, question_id: str) -> Optional[Dict[str, Any]]:
        """Get a single question."""
        response = self.client.table("questions")\
            .select("*")\
            .eq("id", question_id)\
            .execute()
        return response.data[0] if response.data else None
    
    # ============ SUBMISSIONS ============
    
    def create_submission(self, quiz_id: str, score: int, total_questions: int,
                         answers_json: str) -> Dict[str, Any]:
        """Create a submission record."""
        submission_id = str(uuid.uuid4())
        percentage = round((score / total_questions * 100), 1) if total_questions > 0 else 0
        
        response = self.client.table("submissions").insert({
            "id": submission_id,
            "quiz_id": quiz_id,
            "submitted_at": datetime.utcnow().isoformat(),
            "score": score,
            "total_questions": total_questions,
            "percentage": percentage,
            "answers_json": answers_json
        }).execute()
        return response.data[0] if response.data else None
    
    def get_submissions_by_quiz(self, quiz_id: str) -> List[Dict[str, Any]]:
        """Get all submissions for a quiz."""
        response = self.client.table("submissions")\
            .select("*")\
            .eq("quiz_id", quiz_id)\
            .order("submitted_at", desc=True)\
            .execute()
        return response.data or []
    
    def get_quiz_stats(self, quiz_id: str) -> Dict[str, Any]:
        """Get stats for a quiz (avg score, submission count, etc)."""
        submissions = self.get_submissions_by_quiz(quiz_id)
        if not submissions:
            return {
                "total_submissions": 0,
                "avg_score": 0,
                "avg_percentage": 0
            }
        
        percentages = [s.get("percentage", 0) for s in submissions]
        avg_percentage = round(sum(percentages) / len(percentages), 1) if percentages else 0
        
        return {
            "total_submissions": len(submissions),
            "avg_score": round(sum([s.get("score", 0) for s in submissions]) / len(submissions), 1),
            "avg_percentage": avg_percentage
        }
