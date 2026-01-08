# Quiz Hub - Quick Start Guide (5 minutes)

## Step 1: Create Supabase Project (2 min)

1. Go to https://supabase.com → Sign up (free)
2. Create new project (name it "quiz-hub")
3. Wait for initialization
4. Go to **Settings → API** → Copy **Project URL** and **anon public key**

## Step 2: Create Database Tables (1 min)

In Supabase dashboard:
1. Click **SQL Editor** (left sidebar)
2. Click **"New Query"**
3. Paste the entire SQL script from [SETUP_DATABASE.sql](SETUP_DATABASE.sql)
4. Click **Run** button

## Step 3: Setup Local Project (2 min)

```bash
# Clone or download the project
cd LiveQuiz

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with your Supabase credentials
# Copy .env.example to .env and fill in your values:
# SUPABASE_URL=<paste from step 1>
# SUPABASE_KEY=<paste from step 1>
# ADMIN_PASSWORD=admin123
```

## Step 4: Run the App (1 min)

```bash
streamlit run app.py
```

Browser opens at `http://localhost:8501` automatically.

## Step 5: Test It!

1. **Create a quiz:**
   - Sidebar: Select "Admin Area"
   - Enter password: `admin123`
   - Click "Create Quiz" tab
   - Enter title: "Test Quiz"
   - Upload `sample_quiz.csv`
   - Click "Create Quiz" → Success! ✅

2. **Take the quiz:**
   - Click "Copy Link" button
   - Open that URL
   - Answer all questions
   - Click "Submit Quiz"
   - See your score! 🎉

---

## Deployment (when ready)

### Streamlit Cloud (easiest, 3 min)
1. Push to GitHub
2. Go to https://share.streamlit.io
3. Select your repo
4. In app settings, add your Supabase credentials
5. Click Deploy ✨

See [README.md](README.md) for detailed deployment guides.

---

## Common Questions

**Q: How do I change the admin password?**
A: Edit `.env` file, change `ADMIN_PASSWORD=` value, restart app.

**Q: Can I use SQLite instead of Supabase?**
A: Yes, but Supabase is recommended for reliability. Contact us if you need SQLite version.

**Q: How many participants can I have?**
A: Supabase free tier handles thousands. See README for scaling tips.

**Q: Can I add more questions or fields?**
A: Yes! Code is modular. See README "Customization" section.

---

**Next:** Read [README.md](README.md) for full documentation.
