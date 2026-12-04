# Student Academic Record System

A Streamlit student records app backed by a local SQLite database. The first run creates `students.db` beside `app.py`; no database server, Supabase project, API key, or connection URL is needed.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The sidebar provides Dashboard, Add Student, View / Search Records, Update Student, and Delete Student pages. The dashboard shows student count, average CGPA, average attendance, department count, and recent student records.

Student details are stored in `students.db` next to `app.py`. Back up that file to preserve the local records. It is ignored by Git so student data is not committed accidentally.
