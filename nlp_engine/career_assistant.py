
import re
from nlp_engine.job_roles import JOB_ROLES


def get_role_details(role):
    """Find a career role from the available job roles."""

    for item in JOB_ROLES:
        if item["title"].lower() == role.lower():
            return item

    return None


def generate_career_response(
    message,
    target_role=None,
    user_skills=None
):
    """Generate rule-based career guidance."""

    message = message.lower().strip()
    user_skills = user_skills or []

    # Greeting — match complete words only
    if re.search(r"\b(hello|hi|hey)\b", message):
        return (
            "Hello! Welcome to SkillBridge AI Career Assistant. "
            "Ask me about career roles, required skills, "
            "learning roadmaps, resumes or interviews."
        )

    # Resume guidance
    if "resume" in message or "cv" in message:
        return (
            "RESUME IMPROVEMENT TIPS\n\n"
            "1. Write a clear professional summary.\n"
            "2. Highlight relevant technical skills.\n"
            "3. Include academic and personal projects.\n"
            "4. Mention internships and certifications.\n"
            "5. Use action words and measurable results.\n"
            "6. Keep the format simple and professional."
        )

    # Interview guidance
    if "interview" in message:
        return (
            "INTERVIEW PREPARATION TIPS\n\n"
            "1. Revise your technical fundamentals.\n"
            "2. Practise role-specific interview questions.\n"
            "3. Prepare to explain your projects.\n"
            "4. Practise aptitude and logical reasoning.\n"
            "5. Improve your communication skills.\n"
            "6. Prepare a short self-introduction."
        )

    # Career role details
    role = get_role_details(target_role) if target_role else None

    if role:
        role_name = role["title"]
        required_skills = role["skills"]
        description = role["description"].strip()

        # Required skills
        if any(word in message for word in [
            "skill", "learn", "requirement", "knowledge"
        ]):
            user_skill_names = {
                skill.lower() for skill in user_skills
            }

            missing_skills = [
                skill for skill in required_skills
                if skill.lower() not in user_skill_names
            ]

            return (
                f"SKILLS TO DEVELOP FOR {role_name.upper()}\n\n"
                + "\n".join(
                    f"{index}. {skill}"
                    for index, skill in enumerate(
                        missing_skills, start=1
                    )
                )
                + "\n\nPractise these skills through projects "
                "and practical exercises."
                if missing_skills
                else
                f"Your listed skills cover the required skills "
                f"for {role_name}. Continue practising and "
                "building projects to strengthen your knowledge."
            )

        # Learning roadmap and preparation
        if any(word in message for word in [
            "roadmap", "prepare", "preparation",
            "start", "begin", "steps"
        ]):
            return (
                f"LEARNING ROADMAP FOR {role_name.upper()}\n\n"
                + "\n".join(
                    f"{index}. Learn {skill}"
                    for index, skill in enumerate(
                        required_skills, start=1
                    )
                )
                + "\n\nBuild at least two practical projects "
                "using these skills and practise explaining them."
            )

        return (
            f"{role_name}\n\n"
            f"{description}\n\n"
            "You can ask me about the skills, learning roadmap, "
            "resume or interview preparation for this role."
        )
    # Custom career role guidance
    if target_role and not role:
        custom_role = target_role.strip()

        if any(word in message for word in [
            "skill", "learn", "requirement", "knowledge"
        ]):
            return (
                f"SKILLS TO EXPLORE FOR {custom_role.upper()}\n\n"
                "Start by researching these areas:\n"
                "1. Core concepts of the field\n"
                "2. Relevant technical tools and technologies\n"
                "3. Practical problem-solving skills\n"
                "4. Communication and teamwork\n"
                "5. Industry-specific knowledge\n\n"
                "The exact skills depend on the responsibilities "
                "of this role. Review current job descriptions "
                "to identify specific requirements."
            )

        if any(word in message for word in [
            "roadmap", "prepare", "preparation", "start", "begin"
        ]):
            return (
                f"LEARNING PLAN FOR {custom_role.upper()}\n\n"
                "1. Understand the fundamentals of the field.\n"
                "2. Learn commonly used tools and technologies.\n"
                "3. Study real-world industry use cases.\n"
                "4. Complete beginner-level practical projects.\n"
                "5. Build a portfolio demonstrating your skills.\n"
                "6. Practise role-specific interview questions.\n\n"
                "Research current job descriptions to personalise "
                "this learning plan further."
            )

        return (
            f"You selected {custom_role}.\n\n"
            "I can provide general guidance about skills, "
            "learning plans, resumes and interview preparation. "
            "For accurate role-specific requirements, use "
            "current job descriptions as a reference."
        )

    # Career exploration
    if "career" in message or "role" in message:
        available_roles = "\n".join(
            f"- {item['title']}" for item in JOB_ROLES
        )

        return (
            "CAREER ROLES AVAILABLE IN SKILLBRIDGE AI\n\n"
            + available_roles
            + "\n\nChoose a role from the list to explore it."
        )

    return (
        "I can help you with:\n\n"
        "1. Exploring career roles\n"
        "2. Identifying required skills\n"
        "3. Creating learning roadmaps\n"
        "4. Improving your resume\n"
        "5. Preparing for interviews\n\n"
        "Please select a career role and ask a specific question."
    )
