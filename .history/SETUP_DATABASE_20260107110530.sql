-- Quiz Hub - Database Schema
-- Run this in Supabase SQL Editor to set up your database
-- Copy and paste the entire script, then click Run

-- Quizzes table
CREATE TABLE quizzes (
  id UUID PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  description TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  is_published BOOLEAN DEFAULT TRUE
);

-- Questions table
CREATE TABLE questions (
  id UUID PRIMARY KEY,
  quiz_id UUID NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
  question_text TEXT NOT NULL,
  option_a TEXT NOT NULL,
  option_b TEXT NOT NULL,
  option_c TEXT NOT NULL,
  option_d TEXT NOT NULL,
  correct_option TEXT NOT NULL CHECK (correct_option IN ('A', 'B', 'C', 'D')),
  explanation TEXT
);

-- Submissions table
CREATE TABLE submissions (
  id UUID PRIMARY KEY,
  quiz_id UUID NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
  submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  score INTEGER NOT NULL,
  total_questions INTEGER NOT NULL,
  percentage FLOAT NOT NULL,
  answers_json TEXT
);

-- Create indexes for performance
CREATE INDEX idx_questions_quiz_id ON questions(quiz_id);
CREATE INDEX idx_submissions_quiz_id ON submissions(quiz_id);
CREATE INDEX idx_quizzes_slug ON quizzes(slug);

-- Verify tables were created
SELECT * FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('quizzes', 'questions', 'submissions');
