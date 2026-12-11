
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

# LOGIN PROTECTION
def login_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return route(*args, **kwargs)
    return wrapper


# RESUME TEXT EXTRACTION
def extract_resume_text(filepath, extension):
    if extension == "pdf":
        document = fitz.open(filepath)
        text = "\n".join(page.get_text() for page in document)
        document.close()
        return text

    if extension == "docx":
        document = Document(filepath)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)

    return ""


# HOME
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered.", "error")
            return redirect(url_for("register"))

        new_user = User(
            full_name=name,
            email=email,
            password=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session.clear()
            session["user_id"] = user.id
            session["user_name"] = user.full_name
            return redirect(url_for("dashboard"))

        flash("Incorrect email or password.", "error")

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():

    user = db.session.get(User, session["user_id"])

    profile = Profile.query.filter_by(
        user_id=user.id
    ).first()

    return render_template(
        "dashboard.html",
        name=session.get("user_name"),
        profile=profile
    )


# USER PROFILE
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    user = db.session.get(User, session["user_id"])

    if not user:
        session.clear()
        return redirect(url_for("login"))

    saved_profile = Profile.query.filter_by(
        user_id=user.id
    ).first()

    if request.method == "POST":

        if not saved_profile:
            saved_profile = Profile(
                user_id=user.id,
                full_name=user.full_name
            )
            db.session.add(saved_profile)

        saved_profile.full_name = request.form.get(
            "full_name", ""
        ).strip()

        saved_profile.user_type = request.form.get("user_type")
        saved_profile.education = request.form.get("education")
        saved_profile.experience = request.form.get("experience")
        saved_profile.preferred_domain = request.form.get("preferred_domain")
        saved_profile.target_role = request.form.get("target_role")

        if not saved_profile.full_name:
            flash("Please enter your full name.", "error")
            return redirect(url_for("profile"))

        user.full_name = saved_profile.full_name
        session["user_name"] = user.full_name

        db.session.commit()

        flash("Your career profile has been saved!", "success")
        return redirect(url_for("profile"))

    return render_template(
        "profile.html",
        user=user,
        profile=saved_profile,
        roles=JOB_ROLES
    )

# LEARNING PROGRESS PAGE
@app.route("/progress")
@login_required
def progress():

    user_id = session["user_id"]

    profile = Profile.query.filter_by(
        user_id=user_id
    ).first()

    if not profile or not profile.target_role:
        flash("Please select your target job role in My Profile first.", "error")
        return redirect(url_for("profile"))

    selected_role = next(
        (role for role in JOB_ROLES
         if role["title"] == profile.target_role),
        None
    )

    if not selected_role:
        flash("Please update your target job role.", "error")
        return redirect(url_for("profile"))

    for skill in selected_role["skills"]:
        existing = LearningProgress.query.filter_by(
            user_id=user_id,
            skill_name=skill
        ).first()

        if not existing:
            db.session.add(
                LearningProgress(
                    user_id=user_id,
                    skill_name=skill,
                    completed=False
                )
            )

    db.session.commit()

    skills = LearningProgress.query.filter_by(
        user_id=user_id
    ).all()

    total_skills = len(skills)

    completed_skills = sum(
        1 for skill in skills if skill.completed
    )

    progress_percentage = round(
        (completed_skills / total_skills) * 100
    ) if total_skills > 0 else 0

    return render_template(
        "progress.html",
        skills=skills,
        total_skills=total_skills,
        completed_skills=completed_skills,
        progress_percentage=progress_percentage
    )


# UPDATE LEARNING PROGRESS
@app.route("/progress/toggle/<int:progress_id>", methods=["POST"])
@login_required
def toggle_progress(progress_id):

    skill = LearningProgress.query.filter_by(
        id=progress_id,
        user_id=session["user_id"]
    ).first_or_404()

    skill.completed = not skill.completed
    db.session.commit()

    return redirect(url_for("progress"))

# JOB DESCRIPTION ANALYZER
@app.route("/job-analyzer", methods=["GET", "POST"])
@login_required
def job_analyzer():

    if request.method == "GET":
        return render_template("job_analyzer.html")

    job_title = request.form.get("job_title", "").strip()
    job_description = request.form.get("job_description", "").strip()
    resume = request.files.get("resume")

    if not job_title or not job_description:
        flash("Please enter the job title and description.", "error")
        return redirect(url_for("job_analyzer"))

    if len(job_description) < 30:
        flash("Please enter a more detailed job description.", "error")
        return redirect(url_for("job_analyzer"))

    if not resume or not resume.filename:
        flash("Please upload your resume.", "error")
        return redirect(url_for("job_analyzer"))

    extension = resume.filename.rsplit(".", 1)[-1].lower()

    if extension not in ["pdf", "docx"]:
        flash("Only PDF and DOCX files are supported.", "error")
        return redirect(url_for("job_analyzer"))

    safe_name = secure_filename(resume.filename)
    unique_name = str(uuid.uuid4()) + "_" + safe_name
    filepath = os.path.join(UPLOAD_FOLDER, unique_name)

    try:
        resume.save(filepath)

        resume_text = extract_resume_text(filepath, extension)

        if len(resume_text.strip()) < 30:
            flash("Could not extract enough text from your resume.", "error")
            return redirect(url_for("job_analyzer"))

        resume_skills = extract_skills(resume_text)
        job_skills = extract_skills(job_description)

        resume_skill_set = {skill.lower() for skill in resume_skills}
        job_skill_set = {skill.lower() for skill in job_skills}

        matched_skills = [
            skill for skill in job_skills
            if skill.lower() in resume_skill_set
        ]

        missing_skills = [
            skill for skill in job_skills
            if skill.lower() not in resume_skill_set
        ]

        skill_match_score = round(
            len(matched_skills) / len(job_skills) * 100, 2
        ) if job_skills else 0

        similarity_score = calculate_similarity(
            resume_text,
            job_description
        )

        return render_template(
            "job_results.html",
            job_title=job_title,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            skill_match_score=skill_match_score,
            similarity_score=similarity_score,
            roadmap=generate_roadmap(missing_skills)
        )

    except Exception as error:
        print("Job analyzer error:", error)
        flash("Something went wrong during job analysis.", "error")
        return redirect(url_for("job_analyzer"))

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

# INTERVIEW PREPARATION
@app.route("/interview", methods=["GET", "POST"])
@login_required
def interview():

    if request.method == "GET":
        return render_template(
            "interview.html",
            roles=JOB_ROLES
        )

    selected_role = request.form.get("role", "").strip()

    if selected_role not in INTERVIEW_QUESTIONS:
        flash("Please select a valid job role.", "error")
        return redirect(url_for("interview"))

    questions = INTERVIEW_QUESTIONS[selected_role]

    return render_template(
        "interview_session.html",
        role=selected_role,
        questions=questions
    )

# INTERVIEW ANSWER EVALUATION
@app.route("/evaluate-answer", methods=["POST"])
@login_required
def evaluate_answer():

    role = request.form.get("role", "").strip()
    answer = request.form.get("answer", "").strip()
    question_index = request.form.get("question_index", "")

    if role not in INTERVIEW_QUESTIONS:
        flash("Invalid interview role.", "error")
        return redirect(url_for("interview"))

    try:
        question_index = int(question_index)
        questions = INTERVIEW_QUESTIONS[role]
        question_data = questions[question_index]
    except (ValueError, IndexError):
        flash("Invalid interview question.", "error")
        return redirect(url_for("interview"))

    if not answer:
        flash("Please enter your answer.", "error")
        return redirect(url_for("interview"))

    keywords = question_data["keywords"]
    answer_lower = answer.lower()

    matched_keywords = [
        keyword for keyword in keywords
        if keyword.lower() in answer_lower
    ]

    missing_keywords = [
        keyword for keyword in keywords
        if keyword.lower() not in answer_lower
    ]

    score = round(
        len(matched_keywords) / len(keywords) * 100
    ) if keywords else 0

    if score >= 75:
        feedback = "Good answer! You covered most of the important concepts."
    elif score >= 40:
        feedback = "Good attempt! Try including more important concepts."
    else:
        feedback = "Keep practising. Review the topic and explain it using more relevant concepts."

    return render_template(
        "interview_feedback.html",
        role=role,
        question=question_data["question"],
        answer=answer,
        score=score,
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
        feedback=feedback
    )

# CAREER ANALYTICS
@app.route("/analytics")
@login_required
def analytics():
    user_id = session["user_id"]

    records = LearningProgress.query.filter_by(
        user_id=user_id
    ).all()

    progress_df = pd.DataFrame([
        {
            "skill": item.skill_name,
            "completed": item.completed
        }
        for item in records
    ])

    if progress_df.empty:
        completed_skills = []
        missing_skills = []
        total_count = 0
        completed_count = 0
    else:
        completed_skills = progress_df.loc[
            progress_df["completed"] == True, "skill"
        ].tolist()

        missing_skills = progress_df.loc[
            progress_df["completed"] == False, "skill"
        ].tolist()

        total_count = len(progress_df)

        completed_count = int(
            np.count_nonzero(
                progress_df["completed"].to_numpy(dtype=bool)
            )
        )

    statistics = calculate_learning_statistics(
        completed_count,
        total_count
    )

    skill_chart_path = os.path.join(
        app.static_folder,
        "images",
        f"skills_{user_id}.png"
    )

    progress_chart_path = os.path.join(
        app.static_folder,
        "images",
        f"progress_{user_id}.png"
    )

    create_skill_chart(
        completed_skills,
        missing_skills,
        skill_chart_path
    )

    create_progress_chart(
        completed_count,
        total_count - completed_count,
        progress_chart_path
    )

    return render_template(
        "analytics.html",
        skill_chart=url_for(
            "static",
            filename=f"images/skills_{user_id}.png"
        ),
        progress_chart=url_for(
            "static",
            filename=f"images/progress_{user_id}.png"
        ),
        total_skills=total_count,
        completed_skills=completed_count,
        progress_percentage=round(
            completed_count / total_count * 100
        ) if total_count else 0,
        average=statistics["average"],
        standard_deviation=statistics["standard_deviation"]
    )


# CAREER EXPLORER
@app.route("/careers")
@login_required
def careers():
    return render_template(
        "careers.html",
        roles=JOB_ROLES
    )

# RESUME ANALYSIS
@app.route("/analyze", methods=["GET", "POST"])
@login_required
def analyze():

    if request.method == "GET":
        return render_template("analyze.html", roles=JOB_ROLES)

    resume = request.files.get("resume")
    career_goal = request.form.get("career_goal", "").strip()

    if not resume or not resume.filename:
        flash("Please select a resume.", "error")
        return redirect(url_for("analyze"))

    extension = resume.filename.rsplit(".", 1)[-1].lower()

    if extension not in ["pdf", "docx"]:
        flash("Only PDF and DOCX files are supported.", "error")
        return redirect(url_for("analyze"))

    selected_role = next(
        (role for role in JOB_ROLES if role["title"] == career_goal),
        None
    )

    if not selected_role:
        flash("Please select a valid career role.", "error")
        return redirect(url_for("analyze"))

    safe_name = secure_filename(resume.filename)
    unique_name = str(uuid.uuid4()) + "_" + safe_name
    filepath = os.path.join(UPLOAD_FOLDER, unique_name)

    try:
        resume.save(filepath)

        resume_text = extract_resume_text(filepath, extension)

        if len(resume_text.strip()) < 30:
            flash(
                "We could not find enough readable text. "
                "Please upload a text-based PDF or DOCX resume.",
                "error"
            )
            return redirect(url_for("analyze"))

        user_skills = extract_skills(resume_text)
        user_skill_set = {skill.lower() for skill in user_skills}

        required_skills = selected_role["skills"]

        matched_skills = [
            skill for skill in required_skills
            if skill.lower() in user_skill_set
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill.lower() not in user_skill_set
        ]

        skill_score = round(
            len(matched_skills) / len(required_skills) * 100, 2
        )

        similarity_score = calculate_similarity(
            resume_text,
            selected_role["description"] + " " + " ".join(required_skills)
        )

        role_results = []

        for role in JOB_ROLES:
            score = calculate_similarity(
                resume_text,
                role["description"] + " " + " ".join(role["skills"])
            )

            role_results.append({
                "title": role["title"],
                "category": role["category"],
                "score": score
            })

        role_results.sort(
            key=lambda item: item["score"],
            reverse=True
        )
        career_roadmap = generate_roadmap(missing_skills)

        return render_template(
            "results.html",
            name=session.get("user_name"),
            selected_role=selected_role,
            user_skills=user_skills,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            skill_score=skill_score,
            similarity_score=similarity_score,
            role_results=role_results[:5],
            career_roadmap=career_roadmap
        )

    except Exception as error:
        print("Resume analysis error:", error)
        flash("Something went wrong while analyzing your resume.", "error")
        return redirect(url_for("analyze"))

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

#career-resources
@app.route("/career-resources")
@login_required
def career_resources():
    articles = scrape_career_articles()

    return render_template(
        "career_resources.html",
        articles=articles
    )

#career-assistant

@app.route("/career-assistant", methods=["GET", "POST"])
@login_required
def career_assistant():

    response = None
    chat_history = session.get("career_chat_history", [])
    active_role = session.get("career_target_role", "")

    if request.method == "POST":

        message = request.form.get("message", "").strip()
        selected_role = request.form.get("target_role", "").strip()
        action = request.form.get("action", "")

        # Clear conversation
        if action == "clear":
            session.pop("career_chat_history", None)
            chat_history = []

        # Switch to general questions
        elif action == "general":
            active_role = ""
            session.pop("career_target_role", None)

        # Update selected career role
        elif selected_role:
            active_role = selected_role
            session["career_target_role"] = active_role

        # Generate AI response
        if message and action not in ["clear", "general"]:

            response = generate_ai_response(
                message,
                active_role if active_role else None
            )

            chat_history.append({
                "role": "user",
                "content": message
            })

            chat_history.append({
                "role": "assistant",
                "content": response
            })

            session["career_chat_history"] = chat_history

    return render_template(
        "career_assistant.html",
        response=response,
        chat_history=chat_history,
        job_roles=JOB_ROLES,
        active_role=active_role
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )