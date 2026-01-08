"""
Quiz service module - business logic for Quiz Hub.
Handles CSV parsing, quiz creation, grading, etc.
"""

import csv
import io
import re
import json
import random
import string
from typing import List, Dict, Tuple, Any, Optional

from db import QuizDB


class CSVParseError(Exception):
    """Raised when CSV parsing fails."""
    pass


class QuizService:
    """Business logic for quiz operations."""
    
    REQUIRED_CSV_COLUMNS = ["Question", "Option A", "Option B", "Option C", "Option D", "Correct Answer"]
    VALID_CORRECT_OPTIONS = {"A", "B", "C", "D"}
    
    def __init__(self):
        self.db = QuizDB()
    
    def parse_csv(self, csv_content: str) -> List[Dict[str, str]]:
        """
        Parse CSV file content into list of questions.
        
        Raises:
            CSVParseError: If CSV is invalid.
        
        Returns:
            List of question dicts with keys: question_text, option_a, option_b, option_c, option_d, correct_option, explanation
        """
        if not csv_content.strip():
            raise CSVParseError("CSV file is empty.")
        
        try:
            reader = csv.DictReader(io.StringIO(csv_content))
            if not reader.fieldnames:
                raise CSVParseError("CSV has no columns.")
            
            # Check required columns
            missing_cols = [col for col in self.REQUIRED_CSV_COLUMNS if col not in reader.fieldnames]
            if missing_cols:
                raise CSVParseError(f"Missing columns: {', '.join(missing_cols)}")
            
            questions = []
            for row_num, row in enumerate(reader, start=2):  # Start at 2 because 1 is header
                # Validate question text
                question_text = row["Question"].strip()
                if not question_text:
                    raise CSVParseError(f"Row {row_num}: Question is empty.")
                
                # Validate options
                options = {
                    "A": row["Option A"].strip(),
                    "B": row["Option B"].strip(),
                    "C": row["Option C"].strip(),
                    "D": row["Option D"].strip(),
                }
                
                for option_key, option_text in options.items():
                    if not option_text:
                        raise CSVParseError(f"Row {row_num}: Option {option_key} is empty.")
                
                # Validate correct answer
                correct_answer = row["Correct Answer"].strip().upper()
                if correct_answer not in self.VALID_CORRECT_OPTIONS:
                    raise CSVParseError(f"Row {row_num}: Correct Answer must be A, B, C, or D (got '{correct_answer}').")
                
                explanation = row.get("Explanation", "").strip() if "Explanation" in reader.fieldnames else ""
                
                questions.append({
                    "question_text": question_text,
                    "option_a": options["A"],
                    "option_b": options["B"],
                    "option_c": options["C"],
                    "option_d": options["D"],
                    "correct_option": correct_answer,
                    "explanation": explanation
                })
            
            if not questions:
                raise CSVParseError("CSV has no valid questions.")
            
            return questions
        
        except csv.Error as e:
            raise CSVParseError(f"CSV parsing error: {e}")
    
    def generate_slug(self, base_text: str) -> str:
        """Generate a URL-friendly slug from text."""
        slug = re.sub(r'[^\w\s-]', '', base_text.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        slug = slug.strip('-')
        if not slug:
            slug = "quiz"
        return slug
    
    def create_slug_unique(self, base_slug: str) -> str:
        """Create a unique slug by appending random suffix if needed."""
        if self.db.is_slug_unique(base_slug):
            return base_slug
        
        # Append random suffix
        for _ in range(10):
            suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
            candidate_slug = f"{base_slug}-{suffix}"
            if self.db.is_slug_unique(candidate_slug):
                return candidate_slug
        
        raise Exception("Could not generate unique slug after 10 attempts.")
    
    def create_quiz_from_csv(self, title: str, description: str, csv_content: str) -> Dict[str, Any]:
        """
        Create quiz from CSV file.
        
        Returns:
            Dict with keys: quiz_id, slug, title, description, question_count
        """
        # Parse CSV
        questions = self.parse_csv(csv_content)
        
        # Create slug
        base_slug = self.generate_slug(title)
        slug = self.create_slug_unique(base_slug)
        
        # Create quiz
        quiz = self.db.create_quiz(title, description, slug)
        quiz_id = quiz["id"]
        
        # Create questions
        for q in questions:
            self.db.create_question(
                quiz_id=quiz_id,
                question_text=q["question_text"],
                option_a=q["option_a"],
                option_b=q["option_b"],
                option_c=q["option_c"],
                option_d=q["option_d"],
                correct_option=q["correct_option"],
                explanation=q["explanation"]
            )
        
        return {
            "quiz_id": quiz_id,
            "slug": slug,
            "title": title,
            "description": description,
            "question_count": len(questions)
        }
    
    def get_quiz_for_participant(self, slug: str) -> Tuple[Optional[Dict], Optional[List[Dict]]]:
        """
        Get quiz and questions for participant view (no correct answers revealed).
        
        Returns:
            (quiz, questions) or (None, None) if quiz not found/not published
        """
        quiz = self.db.get_quiz_by_slug(slug)
        if not quiz or not quiz.get("is_published"):
            return None, None
        
        questions = self.db.get_questions_by_quiz(quiz["id"])
        
        # Remove correct_option and explanation from questions before returning to participant
        sanitized_questions = []
        for q in questions:
            sanitized_questions.append({
                "id": q["id"],
                "question_text": q["question_text"],
                "option_a": q["option_a"],
                "option_b": q["option_b"],
                "option_c": q["option_c"],
                "option_d": q["option_d"]
            })
        
        return quiz, sanitized_questions
    
    def grade_submission(self, quiz_id: str, participant_answers: Dict[str, str]) -> Tuple[int, int, List[Dict]]:
        """
        Grade a submission.
        
        Args:
            quiz_id: Quiz ID
            participant_answers: Dict mapping question_id -> selected_option (A/B/C/D)
        
        Returns:
            (score, total_questions, detailed_results)
            where detailed_results is list of dicts with: question_id, selected, correct, is_correct, explanation
        """
        questions = self.db.get_questions_by_quiz(quiz_id)
        score = 0
        detailed_results = []
        
        for question in questions:
            question_id = question["id"]
            selected_option = participant_answers.get(question_id, "").upper()
            correct_option = question["correct_option"]
            
            is_correct = (selected_option == correct_option)
            if is_correct:
                score += 1
            
            detailed_results.append({
                "question_id": question_id,
                "question_text": question["question_text"],
                "selected": selected_option or "Not answered",
                "correct": correct_option,
                "is_correct": is_correct,
                "explanation": question.get("explanation", ""),
                "option_a": question["option_a"],
                "option_b": question["option_b"],
                "option_c": question["option_c"],
                "option_d": question["option_d"]
            })
        
        total_questions = len(questions)
        return score, total_questions, detailed_results
    
    def submit_quiz(self, quiz_id: str, participant_answers: Dict[str, str]) -> Tuple[int, int, float, str, List[Dict]]:
        """
        Submit quiz and return results.
        
        Returns:
            (score, total, percentage, message, detailed_results)
        """
        score, total, detailed_results = self.grade_submission(quiz_id, participant_answers)
        percentage = round((score / total * 100), 1) if total > 0 else 0
        
        # Generate message based on percentage
        if percentage >= 80:
            message = "🎉 Great job! You nailed it!"
        elif percentage >= 50:
            message = "👍 Good effort! Keep practicing!"
        else:
            message = "💪 Keep practicing! You'll improve!"
        
        # Save submission to database
        answers_json = json.dumps(participant_answers)
        self.db.create_submission(quiz_id, score, total, answers_json)
        
        return score, total, percentage, message, detailed_results
    
    def get_performance_message(self, percentage: float) -> str:
        """Get message based on performance percentage."""
        if percentage >= 80:
            return "🎉 Great job! You nailed it!"
        elif percentage >= 50:
            return "👍 Good effort! Keep practicing!"
        else:
            return "💪 Keep practicing! You'll improve!"
