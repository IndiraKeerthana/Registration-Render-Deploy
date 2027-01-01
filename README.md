# Registration Form Deployment Demo

Flask registration form integrating PostgreSQL persistence and a Groq AI response demo.

## Local setup

1. Install dependencies: `python -m pip install -r requirements.txt`.
2. Create a local PostgreSQL database with a `students` table containing `name`, `email`, `age`, `course`, `city`, and `response` columns.
3. Set `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_PORT`, and `GROQ_API_KEY` through environment variables or an untracked `.env` file.
4. Run `python app.py` and open `http://127.0.0.1:5000`.

The form stores registration data alongside an AI-generated response to a generic greeting. It does not implement account registration, authentication or a personalized response workflow. Use synthetic test data only; the live database and API require configuration.

## Author

[Indira Keerthana](https://github.com/IndiraKeerthana)
