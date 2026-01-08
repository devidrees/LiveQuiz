# Quiz Hub - Architecture & Code Overview

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     STREAMLIT FRONTEND                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  app.py - Main Router                               │   │
│  │  ├─ Admin Mode (password protected)                  │   │
│  │  └─ Quiz Mode (participant quiz taking)             │   │
│  └──────────────────────────────────────────────────────┘   │
│           ↓                                  ↓                │
│  ┌──────────────────────┐    ┌──────────────────────────┐   │
│  │  ui_admin.py         │    │  ui_quiz.py              │   │
│  │  - Quiz creation     │    │  - Question rendering    │   │
│  │  - Quiz management   │    │  - Answer collection     │   │
│  │  - Upload CSV        │    │  - Submission & grading  │   │
│  │  - Statistics        │    │  - Results display       │   │
│  └──────────────────────┘    └──────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
           ↓                                  ↓
┌──────────────────────────────────────────────────────────────┐
│            BUSINESS LOGIC LAYER (Python)                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  quiz_service.py                                     │   │
│  │  ├─ parse_csv()          - CSV validation & parsing │   │
│  │  ├─ create_quiz_from_csv() - Create quiz + Q's      │   │
│  │  ├─ grade_submission()    - Score calculation       │   │
│  │  ├─ submit_quiz()         - Full submission flow    │   │
│  │  ├─ generate_slug()       - URL slug generation     │   │
│  │  └─ get_performance_message() - Feedback messages  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
           ↓
┌──────────────────────────────────────────────────────────────┐
│               DATABASE LAYER (db.py)                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  QuizDB - Supabase PostgreSQL Client                │   │
│  │  ├─ Quizzes CRUD                                     │   │
│  │  ├─ Questions CRUD                                   │   │
│  │  ├─ Submissions CRUD                                │   │
│  │  └─ Statistics queries                               │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
           ↓
┌──────────────────────────────────────────────────────────────┐
│              SUPABASE (PostgreSQL Database)                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Tables:                                              │   │
│  │ • quizzes (id, slug, title, desc, created_at, pub)  │   │
│  │ • questions (id, quiz_id, q_text, options, answer)  │   │
│  │ • submissions (id, quiz_id, score, %, answers_json) │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### 1. Admin Creating a Quiz

```
Admin uploads CSV
        ↓
   app.py (Admin Mode)
        ↓
   ui_admin.py::render_admin()
        ↓
   quiz_service.parse_csv()  ← Validates CSV format
        ↓
   quiz_service.create_quiz_from_csv()
        ├→ generate_slug() ← Creates URL-friendly slug
        ├→ create_quiz_unique() ← Ensures unique slug
        ↓
   db.QuizDB.create_quiz() ← Inserts quiz to DB
        ↓
   db.QuizDB.create_question() ← Inserts questions (loop)
        ↓
   Success! Quiz created, shareable link generated
```

### 2. Participant Taking a Quiz

```
Participant enters quiz slug or clicks link
        ↓
   app.py reads query_params["quiz"]
        ↓
   ui_quiz.render_quiz(slug)
        ↓
   quiz_service.get_quiz_for_participant(slug)
        ├→ db.get_quiz_by_slug() ← Fetch quiz
        ├→ db.get_questions_by_quiz() ← Fetch questions
        └→ Remove correct_option (client-side safety)
        ↓
   ui_quiz renders questions (radio buttons)
        ↓
   Participant selects answers (stored in st.session_state)
        ↓
   Participant clicks "Submit Quiz"
        ↓
   quiz_service.submit_quiz(quiz_id, answers)
        ├→ grade_submission() ← Compare answers to correct
        ├→ Calculate score & percentage
        ├→ db.create_submission() ← Save to database
        └→ get_performance_message() ← Generate feedback
        ↓
   ui_quiz displays results + detailed feedback
```

### 3. Admin Viewing Statistics

```
Admin clicks "Stats" on quiz
        ↓
   db.get_submissions_by_quiz(quiz_id)
        ↓
   db.get_quiz_stats(quiz_id)
        ├→ Count total submissions
        ├→ Calculate average percentage
        └→ Calculate average score
        ↓
   ui_admin displays stats table & metrics
```

---

## Module Details

### `app.py` - Main Application
**Purpose:** Routing, URL handling, session management  
**Key Functions:**
- `main()` - Route logic based on URL params and sidebar selection
- Initializes Streamlit config (page title, layout, etc.)
- Applies custom CSS styling

**Key Decisions:**
- Uses `st.query_params` for quiz slug (cleaner URLs)
- Stores admin auth in `st.session_state.admin_authenticated`
- Base URL configurable via environment variable

---

### `db.py` - Database Client
**Purpose:** All database operations  
**Key Class:** `QuizDB`  
**Key Methods:**
- `create_quiz()` - Insert new quiz
- `get_quizzes()` - Fetch all (for admin list)
- `get_quiz_by_slug()` - Fetch by URL slug (participant)
- `create_question()` - Insert question
- `get_questions_by_quiz()` - Fetch all Q's for quiz
- `create_submission()` - Save participant result
- `get_submissions_by_quiz()` - Get all submissions
- `get_quiz_stats()` - Aggregate stats

**Design Pattern:** Wrapper around Supabase client for cleaner, typed interface

---

### `quiz_service.py` - Business Logic
**Purpose:** Quiz operations, CSV parsing, grading  
**Key Class:** `QuizService`  
**Key Methods:**

**CSV Handling:**
- `parse_csv()` - Validates & parses CSV file
  - Checks required columns
  - Validates correct answer is A/B/C/D
  - Handles empty cells
- `create_quiz_from_csv()` - Full quiz creation flow

**Slug Generation:**
- `generate_slug()` - Converts title to URL slug
- `create_slug_unique()` - Ensures slug uniqueness

**Grading:**
- `grade_submission()` - Compares answers to correct options
- `submit_quiz()` - Complete submission flow
  - Grades
  - Calculates percentage
  - Saves to DB
  - Generates feedback message

**Feedback:**
- `get_performance_message()` - Tier-based messages
  - ≥80% → "Great job!"
  - 50-79% → "Good effort!"
  - <50% → "Keep practicing!"

---

### `ui_admin.py` - Admin Dashboard
**Purpose:** Admin interface for quiz management  
**Key Functions:**
- `render_admin()` - Main admin dashboard
  - Tab 1: Create Quiz
  - Tab 2: Manage Quizzes (list, toggle, preview, stats, delete)
- `check_admin_password()` - Authentication gate

**Features:**
- CSV upload with error handling
- Real-time quiz creation feedback
- Quiz statistics (submissions, avg score)
- Quiz preview (read-only)
- Publish/unpublish toggle
- Delete with confirmation
- Shareable link copy

---

### `ui_quiz.py` - Quiz Interface
**Purpose:** Participant quiz experience  
**Key Function:** `render_quiz(slug)`

**Phases:**
1. **Loading Phase:** Fetch quiz & questions, verify published
2. **Question Phase:** 
   - Render each question with 4 radio options
   - Progress indicator
   - Submit button (disabled if incomplete)
3. **Results Phase:**
   - Score display (X/Y + %)
   - Performance message
   - Detailed review of each question
   - Show explanations
   - Show correct vs. selected answer
   - Back to home button

---

## Session State Management

```
Session State Structure:
├─ admin_authenticated (bool) - Is user logged in to admin?
├─ base_url (str) - For generating shareable links
├─ quiz_answers (dict) - Participant's current answers
│  └─ question_id → selected_option (A/B/C/D)
├─ quiz_submitted (bool) - Has quiz been submitted?
├─ quiz_score (int) - Score received
├─ quiz_total (int) - Total questions
├─ quiz_percentage (float) - Percentage score
├─ quiz_message (str) - Performance feedback
├─ quiz_details (list) - Detailed results per question
└─ Various modal states (preview, stats, delete confirmations)
```

---

## Database Schema

### `quizzes` table
```sql
id (UUID)          -- Primary key
slug (TEXT)        -- Unique URL identifier
title (TEXT)       -- Quiz name
description (TEXT) -- Optional description
created_at (TIMESTAMP) -- When quiz was created
is_published (BOOL)    -- Published/unpublished toggle
```

### `questions` table
```sql
id (UUID)              -- Primary key
quiz_id (UUID FK)      -- Which quiz this belongs to
question_text (TEXT)   -- Question
option_a/b/c/d (TEXT)  -- Answer choices
correct_option (CHAR)  -- One of: A, B, C, D
explanation (TEXT)     -- Optional, shown after submit
```

### `submissions` table
```sql
id (UUID)              -- Primary key
quiz_id (UUID FK)      -- Which quiz was taken
submitted_at (TIMESTAMP) -- When submitted
score (INT)            -- Questions correct
total_questions (INT)  -- Total questions
percentage (FLOAT)     -- Percentage score
answers_json (TEXT)    -- JSON of participant answers
```

---

## Security Architecture

```
User Request
    ↓
Routes:
├─ Admin Mode → check_admin_password() ← GATE
│  └─ If correct password → Access granted
│  └─ Else → Show password field
│
└─ Participant Mode → No auth needed
   └─ Read quiz slug from URL
   └─ Fetch only published quizzes
   └─ No access to correct_option or admin controls

Correct Answers:
├─ Stored in database (server-side only)
├─ questions.correct_option column
├─ NOT sent to client during quiz
├─ Only revealed AFTER submission
├─ Grading done server-side (quiz_service.grade_submission)
```

---

## Error Handling

```
CSV Upload Errors:
├─ Empty file
├─ Missing required columns
├─ Invalid correct answer value
├─ Empty question or option cells
└─ → Caught by quiz_service.parse_csv()
    → CSVParseError raised
    → ui_admin catches & displays to user

Database Errors:
├─ Connection issues
├─ Constraint violations (duplicate slug)
└─ → Caught in try/except blocks
    → User-friendly error messages

Quiz Access Errors:
├─ Quiz not found
├─ Quiz not published
└─ → ui_quiz shows "Quiz not available"
```

---

## Performance Considerations

| Operation | Expected Time | Optimization |
|-----------|---------------|---------------|
| Create quiz (10 questions) | <500ms | Bulk insert |
| Fetch quiz + questions | <100ms | Indexed slug + FK |
| Grade submission | <50ms | In-memory comparison |
| Save submission | <100ms | Single DB insert |
| List quizzes (50 total) | <200ms | Index on created_at |

**Caching Opportunities (future):**
```python
@st.cache_data(ttl=3600)
def get_quizzes_cached():
    return service.db.get_quizzes()
```

---

## Future Enhancement Points

1. **User Accounts:** Track participants, see personal history
2. **Quiz Timing:** Add question timer, total quiz timer
3. **Question Types:** Add multiple-select, essay, matching
4. **Analytics:** More detailed reporting & visualizations
5. **Collaboration:** Teachers sharing quizzes, groups
6. **Mobile App:** Native iOS/Android version
7. **Export:** Results to CSV, quiz templates
8. **Branching:** Different paths based on answers
9. **Shuffle:** Randomize question/option order
10. **Multimedia:** Images, videos, audio in questions

---

## Testing Checklist

For future test suite:

```python
# db.py
test_create_quiz()
test_get_quiz_by_slug()
test_slug_uniqueness()
test_cascade_delete()

# quiz_service.py
test_parse_csv_valid()
test_parse_csv_invalid_format()
test_parse_csv_missing_column()
test_grade_submission_perfect()
test_grade_submission_partial()
test_slug_generation()
test_slug_collision_handling()

# ui_admin.py & ui_quiz.py
test_admin_password_required()
test_quiz_creation_flow()
test_quiz_submission_flow()
test_correct_answer_hidden_before_submit()
```

---

**This architecture is designed for easy modification and scaling. Happy coding!** 🚀
