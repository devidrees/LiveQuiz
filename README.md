# Quiz Hub - Live Quiz from CSV

A simple, elegant web app for creating and sharing quizzes from CSV files. Built with **Streamlit** and **Supabase**.

## Features

✨ **For Admins:**
- Upload CSV files to create quizzes instantly
- Auto-generated shareable links
- Publish/unpublish quizzes
- View submission statistics
- Preview and manage quizzes
- Password-protected admin area

✨ **For Participants:**
- Clean, simple quiz interface
- Real-time progress tracking
- Immediate score feedback
- Performance-based messages
- Review correct answers after submission
- No sign-up required

## Tech Stack

- **Frontend:** [Streamlit](https://streamlit.io) (Python web UI)
- **Database:** [Supabase](https://supabase.com) (PostgreSQL + Auth)
- **Hosting Options:** Streamlit Community Cloud, Render, Railway, or self-hosted

## Quick Start (Local Development)

### 1. Clone/Setup the Repository

```bash
# Create directory
mkdir quiz-hub
cd quiz-hub

# Initialize git (optional)
git init
```

### 2. Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 3. Set Up Supabase (Persistent Database)

Go to [https://supabase.com](https://supabase.com) and create a free account.

#### A. Create a new project
1. Click "New Project"
2. Choose a name, set password, select region
3. Wait for project to initialize (2-3 min)

#### B. Create database tables

In the Supabase dashboard, go to **SQL Editor** and run this script:

```sql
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
  quiz_id UUID REFERENCES quizzes(id) ON DELETE CASCADE,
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
  quiz_id UUID REFERENCES quizzes(id) ON DELETE CASCADE,
  submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  score INTEGER NOT NULL,
  total_questions INTEGER NOT NULL,
  percentage FLOAT NOT NULL,
  answers_json TEXT
);

-- Add indexes for performance
CREATE INDEX idx_questions_quiz_id ON questions(quiz_id);
CREATE INDEX idx_submissions_quiz_id ON submissions(quiz_id);
CREATE INDEX idx_quizzes_slug ON quizzes(slug);
```

#### C. Get API credentials

1. Go to **Settings > API**
2. Copy your **Project URL** and **anon public key**
3. Keep these safe!

### 4. Create `.env` file

Create a `.env` file in your project root:

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-anon-public-key
ADMIN_PASSWORD=your-secure-password-here
BASE_URL=http://localhost:8501
```

**Replace values with your actual Supabase credentials.**

### 5. Run the app locally

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### 6. Test it!

1. Go to Admin Area (top left)
2. Enter your `ADMIN_PASSWORD`
3. Upload the included `sample_quiz.csv`
4. Enter a quiz title (e.g., "General Knowledge")
5. Click "Create Quiz"
6. Copy the shareable link and test as a participant!

---

## Using Streamlit Secrets (Recommended for Cloud)

For **Streamlit Community Cloud** (and other cloud hosts), use Streamlit Secrets instead of `.env`:

1. In your app, click **Settings > Secrets**
2. Paste this TOML:

```toml
SUPABASE_URL = "https://your-project-id.supabase.co"
SUPABASE_KEY = "your-anon-public-key"
ADMIN_PASSWORD = "your-secure-password-here"
BASE_URL = "https://your-app-url.streamlit.app"
```

Code automatically loads from `st.secrets` as fallback.

---

## CSV Format

Your CSV must have these columns:

| Column | Type | Required | Notes |
|--------|------|----------|-------|
| Question | Text | Yes | Question text |
| Option A | Text | Yes | First answer option |
| Option B | Text | Yes | Second answer option |
| Option C | Text | Yes | Third answer option |
| Option D | Text | Yes | Fourth answer option |
| Correct Answer | A/B/C/D | Yes | Must be exactly A, B, C, or D |
| Explanation | Text | No | Shown to participants after submit |

### Example CSV

```csv
Question,Option A,Option B,Option C,Option D,Correct Answer,Explanation
What is 2+2?,3,4,5,6,B,2+2 equals 4
What is the capital of France?,London,Paris,Berlin,Madrid,B,Paris is France's capital
```

See `sample_quiz.csv` for a complete example.

---

## Project Structure

```
quiz-hub/
├── app.py                  # Main Streamlit app
├── db.py                   # Supabase database client
├── quiz_service.py         # Business logic (CSV parsing, grading)
├── ui_admin.py             # Admin dashboard UI
├── ui_quiz.py              # Quiz participant UI
├── requirements.txt        # Python dependencies
├── sample_quiz.csv         # Example quiz CSV
├── .env                    # Local environment variables (don't commit!)
├── .streamlit/
│   └── secrets.toml        # Cloud secrets (don't commit!)
└── README.md               # This file
```

---

## Deployment

### Option 1: Streamlit Community Cloud (Easiest)

1. Push your code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Add secrets in the app settings (see "Streamlit Secrets" section)
5. Done! Your app is live.

### Option 2: Render (with persistent disk)

1. Create a GitHub repo with your code
2. Go to [render.com](https://render.com)
3. Click "New +" → "Web Service"
4. Connect your GitHub repo
5. Set **Build Command:** `pip install -r requirements.txt`
6. Set **Start Command:** `streamlit run app.py --server.port=10000`
7. Add environment variables under "Env"
8. Deploy!

### Option 3: Railway.app

Similar to Render. Railway auto-detects Streamlit apps.

### Option 4: Self-Hosted (Docker)

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

Build and run:

```bash
docker build -t quiz-hub .
docker run -p 8501:8501 -e SUPABASE_URL=... -e SUPABASE_KEY=... quiz-hub
```

---

## Usage Guide

### For Admins

1. **Access Admin Area:**
   - On home page, select "Admin Area" from sidebar
   - Enter your `ADMIN_PASSWORD`

2. **Create a Quiz:**
   - Tab: "Create Quiz"
   - Enter quiz title & description
   - Upload CSV file (see CSV format above)
   - Click "Create Quiz"
   - Copy the shareable link

3. **Manage Quizzes:**
   - Tab: "Manage Quizzes"
   - Toggle "Published" to show/hide quiz
   - View submission stats
   - Preview quiz questions
   - Delete quiz (with confirmation)

### For Participants

1. **Take a Quiz:**
   - Enter quiz code (slug) on home page, OR
   - Use the shareable link provided by admin

2. **Answer Questions:**
   - Select one answer per question (radio button)
   - Progress bar shows answered count
   - All questions must be answered to submit

3. **Submit & See Results:**
   - Click "Submit Quiz"
   - See immediate score & performance message
   - Review correct/incorrect answers
   - See explanations for each question

---

## Customization

The code is designed to be easy to modify. Here are common customizations:

### Change App Name/Branding

**In `app.py`:**
```python
st.set_page_config(
    page_title="My Awesome Quizzes",
    page_icon="🎓",
    ...
)
st.sidebar.title("My Awesome Quizzes")
```

### Change Admin Password

Set in your `.env` or Streamlit Secrets:
```
ADMIN_PASSWORD=your-new-secure-password
```

### Modify Performance Messages

**In `quiz_service.py`**, function `get_performance_message()`:
```python
def get_performance_message(self, percentage: float) -> str:
    if percentage >= 90:
        return "🏆 Outstanding work!"
    elif percentage >= 70:
        return "😊 Good job!"
    else:
        return "📚 Keep learning!"
```

### Customize Styling

**In `app.py`**, the CSS section under `CUSTOM CSS`:
```python
st.markdown("""
<style>
    h1 { color: #your-color; }
    .stButton > button { background: #your-color; }
</style>
""", unsafe_allow_html=True)
```

### Add More Fields to Quizzes

Modify the Supabase schema to add columns (e.g., `time_limit`, `tags`, `category`), then update:
- `db.py` - add columns to create_quiz
- `ui_admin.py` - add UI fields
- `quiz_service.py` - update logic

---

## Security Notes

✅ **What's Protected:**
- Admin area requires password
- Correct answers stored server-side (never sent to client)
- Participants can't access admin controls
- Published/unpublished toggle controls visibility

⚠️ **Best Practices:**
- Use a strong `ADMIN_PASSWORD` (min 12 chars, mix case/numbers)
- Don't commit `.env` or `secrets.toml` to Git
- Add to `.gitignore`:
  ```
  .env
  .streamlit/secrets.toml
  __pycache__/
  *.pyc
  venv/
  ```
- In production, enable HTTPS (cloud hosts do this automatically)
- Consider rate limiting for high-traffic scenarios (see optional Redis setup)

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'supabase'"

```bash
pip install -r requirements.txt
# Or manually:
pip install supabase streamlit pandas
```

### "SUPABASE_URL and SUPABASE_KEY not set"

Make sure your `.env` file exists and contains:
```
SUPABASE_URL=your-url
SUPABASE_KEY=your-key
```

Or set environment variables in terminal:
```bash
# Windows (cmd)
set SUPABASE_URL=your-url
set SUPABASE_KEY=your-key

# macOS/Linux
export SUPABASE_URL=your-url
export SUPABASE_KEY=your-key
```

### Quiz not showing up

- Check that the quiz is **published** (toggle in Manage Quizzes)
- Verify the slug in the URL matches the quiz slug
- Check quiz was created successfully (success message should appear)

### CSV upload fails

- Check CSV has all required columns (see CSV Format section)
- Ensure "Correct Answer" column has only A, B, C, or D
- No empty cells in required fields
- Try with `sample_quiz.csv` first to verify format

### Scores not saved

- Check Supabase connection (verify SUPABASE_URL and SUPABASE_KEY)
- Ensure `submissions` table exists in Supabase
- Check Supabase table permissions (Row Level Security might block inserts)

### Can't access admin area

- Verify `ADMIN_PASSWORD` environment variable is set
- Streamlit Secrets on cloud: check Settings > Secrets
- Try hardcoded password temporarily for debugging (not recommended)

---

## Performance Tips

- Supabase free tier supports ~50K requests/month
- For high volume, consider:
  - Pagination in quiz lists
  - Caching with `@st.cache_data`
  - Moving to Supabase Pro plan

Example caching in `db.py`:
```python
@st.cache_data(ttl=3600)
def get_quizzes_cached(self):
    return self.get_quizzes()
```

---

## Future Enhancements

- User accounts & profile tracking
- Quiz timing/timer
- Question shuffling
- Leaderboards
- Export results to CSV
- Quiz analytics/reporting
- Mobile app
- API for third-party integrations
- Question bank/question reuse
- Quiz templates

---

## License

MIT License - feel free to use and modify!

---

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review code comments in respective modules
3. Check Supabase docs: https://supabase.com/docs

---

## File Overview

### `app.py`
Main entry point. Handles routing (admin vs participant), query params, sidebar navigation.

### `db.py`
Supabase client wrapper. All database CRUD operations (create, read, update, delete).

### `quiz_service.py`
Business logic layer:
- CSV parsing & validation
- Slug generation
- Quiz grading & scoring
- Performance messages

### `ui_admin.py`
Admin dashboard UI. Password auth, quiz creation, management, stats.

### `ui_quiz.py`
Participant quiz UI. Question rendering, answer collection, submission, results display.

---

**Made with ❤️ for educators and quiz creators.**

Happy quizzing! 🎯
