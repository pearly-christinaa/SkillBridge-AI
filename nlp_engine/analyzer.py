
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Download required NLP resources
try:
    stopwords.words("english")
except LookupError:
    nltk.download("stopwords", quiet=True)

stemmer = PorterStemmer()
stop_words = set(stopwords.words("english"))


def preprocess_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z\s]", " ", text)

    words = text.split()

    cleaned_words = [
        stemmer.stem(word)
        for word in words
        if word not in stop_words and len(word) > 2
    ]

    return " ".join(cleaned_words)


def calculate_similarity(resume_text, job_description):
    documents = [
        preprocess_text(resume_text),
        preprocess_text(job_description)
    ]

    vectorizer = TfidfVectorizer()

    tfidf_matrix = vectorizer.fit_transform(documents)

    similarity = cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:2]
    )[0][0]

    return round(similarity * 100, 2)


def extract_skills(text):
    skill_list = [
        "python", "java", "c++", "sql", "machine learning",
        "deep learning", "data analysis", "power bi",
        "excel", "tableau", "pandas", "numpy",
        "scikit-learn", "flask", "django", "html",
        "css", "javascript", "react", "tensorflow",
        "nlp", "statistics", "aws", "azure",
        "docker", "git", "communication",
        "problem solving", "leadership"
    ]

    text_lower = text.lower()

    found_skills = []

    for skill in skill_list:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text_lower):
            found_skills.append(skill.title())

    return sorted(set(found_skills))
