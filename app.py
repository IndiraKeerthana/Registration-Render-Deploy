from contextlib import closing

from flask import Flask, Response, render_template, request
import os
from openai import OpenAI
import psycopg2
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)


def generate():
    client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": "Hello"}],
    )
    return response.choices[0].message.content


def connect_database():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT"),
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    values = {field: request.form.get(field, "").strip()
              for field in ("name", "email", "age", "course", "city")}
    if not all(values.values()) or "@" not in values["email"]:
        return "Please complete all fields and provide a valid email address.", 400
    try:
        age = int(values["age"])
        if not 1 <= age <= 120:
            raise ValueError
    except ValueError:
        return "Please provide a valid age.", 400

    try:
        response = generate()
        if not isinstance(response, str) or not response.strip():
            raise ValueError("Empty AI response")
    except Exception:
        app.logger.warning("AI response generation failed")
        return "AI service is unavailable. Please try again.", 503

    try:
        with closing(connect_database()) as conn:
            with conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO students(name,email,age,course,city,response) VALUES(%s,%s,%s,%s,%s,%s)",
                        (values["name"], values["email"], age, values["course"], values["city"], response),
                    )
    except Exception:
        app.logger.warning("Registration storage failed")
        return "Unable to save registration. Please try again.", 500

    return Response(response, mimetype="text/plain")


if __name__ == "__main__":
    app.run()
