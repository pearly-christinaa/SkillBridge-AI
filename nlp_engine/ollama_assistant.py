
import ollama


def generate_ai_response(message, target_role=None):
    role_context = target_role if target_role else "Not specified"

    system_prompt = """
    You are SkillBridge AI, a friendly and professional career guidance assistant.

    Help students and job seekers with:
    - Career options and job roles
    - Required technical and soft skills
    - Learning roadmaps
    - Resume improvement
    - Interview preparation
    - Career planning

    Give practical, accurate, beginner-friendly answers.
    Use headings and numbered steps when helpful.
    Avoid unnecessary complicated explanations.
    If you are unsure about something, say so.
    """

    user_prompt = f"""
    Selected career role: {role_context}

    User's question: {message}

    Give a helpful and relevant answer.
    """

    try:
        response = ollama.chat(
            model="qwen2.5:3b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )

        return response.message.content

    except Exception as error:
        return f"Sorry, the AI assistant could not respond. Error: {error}"
