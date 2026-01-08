# Deployment Checklist

Use this checklist when deploying Quiz Hub to production.

## Pre-Deployment

- [ ] Test app locally with sample quiz
- [ ] Verify all features work:
  - [ ] Admin login
  - [ ] CSV upload
  - [ ] Quiz creation
  - [ ] Participant quiz taking
  - [ ] Score calculation
  - [ ] Quiz deletion
- [ ] Update `BASE_URL` in `.env` to your production URL
- [ ] Change `ADMIN_PASSWORD` to a strong, unique password
- [ ] Review all environment variables are set

## Supabase Setup

- [ ] Supabase project created
- [ ] Database tables created (run SETUP_DATABASE.sql)
- [ ] API credentials obtained (URL and anon key)
- [ ] Row Level Security (RLS) policies reviewed (optional but recommended)

## Deployment to Cloud

### Streamlit Community Cloud
- [ ] Code pushed to GitHub (with `.env` and `secrets.toml` in `.gitignore`)
- [ ] Streamlit account created
- [ ] App connected to GitHub repo
- [ ] Secrets added in app settings (SUPABASE_URL, SUPABASE_KEY, ADMIN_PASSWORD)
- [ ] BASE_URL set to https://YOUR-USERNAME-YOUR-APP.streamlit.app
- [ ] App deployed and tested

### Render / Railway / Other
- [ ] Code pushed to GitHub
- [ ] Service created and connected to repo
- [ ] Environment variables set (SUPABASE_URL, SUPABASE_KEY, ADMIN_PASSWORD, BASE_URL)
- [ ] Deployment tested with real URL

## Post-Deployment

- [ ] Test with production URL (not localhost)
- [ ] Admin login works with new password
- [ ] Create a test quiz
- [ ] Verify quiz is accessible via shareable link
- [ ] Test submission and scoring
- [ ] Check Supabase dashboard for data (quizzes, questions, submissions created)

## Monitoring

- [ ] Monitor Supabase usage (queries, storage)
- [ ] Check Streamlit logs for errors
- [ ] Test quiz loading time with various quiz sizes
- [ ] Monitor admin password security (change periodically)

## Security Checklist

- [ ] ADMIN_PASSWORD is strong (min 12 chars, mixed case, numbers)
- [ ] Secrets never committed to Git (check `.gitignore`)
- [ ] HTTPS enabled (cloud hosts provide this)
- [ ] Row Level Security (RLS) enabled on Supabase (optional, for extra security)
- [ ] Regular backups of Supabase data (enable in Supabase settings)

## Scaling (if needed)

- [ ] Monitor Supabase free tier limits
- [ ] Consider upgrading plan if approaching limits
- [ ] Add caching layer if slow (`@st.cache_data`)
- [ ] Consider CDN for static assets if needed

## Customization (before launch)

- [ ] App name/branding updated in app.py and README
- [ ] Custom CSS styling added (if desired)
- [ ] Sample quiz updated or removed
- [ ] Documentation updated with your details
- [ ] Contact/support info added

---

## Troubleshooting During Deployment

| Issue | Solution |
|-------|----------|
| "Secrets not found" | Add secrets in cloud provider settings, not .env |
| "Database connection failed" | Verify SUPABASE_URL and SUPABASE_KEY are correct |
| "Quiz not showing" | Check is_published=true in database |
| "Admin login fails" | Verify ADMIN_PASSWORD matches environment variable |
| "File upload fails" | Check Supabase storage quota (unlikely on free tier) |

---

## Environment Variables Summary

| Variable | Where to Set | Value |
|----------|--------------|-------|
| SUPABASE_URL | .env (local) / Secrets (cloud) | https://YOUR-ID.supabase.co |
| SUPABASE_KEY | .env (local) / Secrets (cloud) | Your anon public key |
| ADMIN_PASSWORD | .env (local) / Secrets (cloud) | Your secure password |
| BASE_URL | .env (local) / Secrets (cloud) | http://localhost:8501 (local) or https://your-app.com (cloud) |

---

Keep this checklist handy for future deployments! ✨
