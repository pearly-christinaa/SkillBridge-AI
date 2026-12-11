
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from docx import Document
import fitz
import os
import uuid
import pandas as pd
import numpy as np

from nlp_engine.analyzer import calculate_similarity, extract_skills
from nlp_engine.job_roles import JOB_ROLES
from nlp_engine.roadmap import generate_roadmap
from nlp_engine.interview_questions import INTERVIEW_QUESTIONS
from nlp_engine.analytics import (
    create_skill_chart,
    create_progress_chart,
    calculate_learning_statistics
)

from nlp_engine.web_scraper import scrape_career_articles
from nlp_engine.ollama_assistant import generate_ai_response


app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "temporary-local-development-key"
)
# Use Neon PostgreSQL on Render; use SQLite for local development.
database_url = os.environ.get("DATABASE_URL", "").strip()

if database_url:
    # Support the older PostgreSQL URL format if supplied by the provider.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://", "postgresql://", 1
        )

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///skillbridge.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

db = SQLAlchemy(app)

UPLOAD_FOLDER = os.path.join(app.root_path, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# DATABASE MODEL
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)


# USER CAREER PROFILE
class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        unique=True,
        nullable=False
    )

    full_name = db.Column(db.String(100), nullable=False)
    user_type = db.Column(db.String(30))
    education = db.Column(db.String(150))
    experience = db.Column(db.String(50))
    preferred_domain = db.Column(db.String(100))
    target_role = db.Column(db.String(100))

# LEARNING PROGRESS MODEL
class LearningProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    skill_name = db.Column(db.String(100), nullable=False)

    completed = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )


# Create the required tables in the selected database on startup.
with app.app_context():
    db.create_all()