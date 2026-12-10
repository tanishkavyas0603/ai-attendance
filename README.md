# SnapClass — AI Classroom Attendance

Smart classroom attendance web app built with **Streamlit**, **Supabase**, **dlib** (face recognition), and **Resemblyzer** (voice recognition).

## Features

- **Teacher Portal**
  - Register/sign in with username & password (`bcrypt`).
  - Create subjects and share class join codes or QR links.
  - Take attendance from classroom photos (Face AI) or recorded audio (Voice AI).
  - Review attendance history, filter by subject, and export records as CSV.
- **Student Portal**
  - Sign in or register with Face ID (+ optional voice profile).
  - Enroll in subjects via join code or QR link and track attended classes.

## Database Setup (Supabase)

1. Create a Supabase project.
2. Open the **SQL Editor** and execute [`supabase_schema.sql`](supabase_schema.sql).

## Local Setup

1. Create and activate a Python 3.11 or 3.12 virtual environment, then install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill in your `SUPABASE_URL` and `SUPABASE_KEY` (and optional `APP_DOMAIN`).
3. Run the app:
   ```bash
   streamlit run app.py
   ```

## Deployment

- **Hugging Face Spaces (Streamlit SDK, recommended for Face + Voice AI):**
  - Create a Streamlit Space (Python 3.11/3.12), push this repo, and set `SUPABASE_URL`, `SUPABASE_KEY`, and `APP_DOMAIN` in **Settings → Variables and secrets**.
- **Streamlit Community Cloud:**
  - Connect your GitHub repo (`app.py`, Python 3.11/3.12) and add `SUPABASE_URL`, `SUPABASE_KEY`, and `APP_DOMAIN` in **App settings → Secrets**.
