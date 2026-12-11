
SKILL_RESOURCES = {
    "Python": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["Python basics", "Functions", "OOP", "File handling"],
        "resource": "https://www.python.org/about/gettingstarted/"
    },
    "SQL": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["SELECT", "Filtering", "Joins", "Subqueries"],
        "resource": "https://www.w3schools.com/sql/"
    },
    "Power Bi": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["Data loading", "Power Query", "DAX", "Visualizations"],
        "resource": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/"
    },
    "Excel": {
        "level": "Beginner",
        "duration": "1 week",
        "topics": ["Formulas", "Functions", "Pivot Tables", "Charts"],
        "resource": "https://support.microsoft.com/en-us/excel"
    },
    "Statistics": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["Mean and median", "Probability", "Distributions", "Hypothesis testing"],
        "resource": "https://www.khanacademy.org/math/statistics-probability"
    },
    "Machine Learning": {
        "level": "Intermediate",
        "duration": "3 weeks",
        "topics": ["Regression", "Classification", "Clustering", "Model evaluation"],
        "resource": "https://scikit-learn.org/stable/tutorial/index.html"
    },
    "Pandas": {
        "level": "Beginner",
        "duration": "1 week",
        "topics": ["DataFrames", "Data cleaning", "Filtering", "Grouping"],
        "resource": "https://pandas.pydata.org/docs/getting_started/"
    },
    "Numpy": {
        "level": "Beginner",
        "duration": "1 week",
        "topics": ["Arrays", "Indexing", "Array operations", "Statistics"],
        "resource": "https://numpy.org/learn/"
    },
    "Java": {
        "level": "Beginner",
        "duration": "3 weeks",
        "topics": ["Syntax", "OOP", "Collections", "Exception handling"],
        "resource": "https://dev.java/learn/"
    },
    "AWS": {
        "level": "Beginner",
        "duration": "3 weeks",
        "topics": ["Cloud basics", "EC2", "S3", "IAM"],
        "resource": "https://skillbuilder.aws/"
    },
    "Docker": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["Images", "Containers", "Dockerfiles", "Volumes"],
        "resource": "https://docs.docker.com/get-started/"
    },
    "Git": {
        "level": "Beginner",
        "duration": "1 week",
        "topics": ["Repositories", "Commits", "Branches", "GitHub"],
        "resource": "https://docs.github.com/en/get-started"
    },
    "Flask": {
        "level": "Intermediate",
        "duration": "2 weeks",
        "topics": ["Routes", "Templates", "Forms", "Database integration"],
        "resource": "https://flask.palletsprojects.com/"
    },
    "Django": {
        "level": "Intermediate",
        "duration": "3 weeks",
        "topics": ["Models", "Views", "Templates", "Authentication"],
        "resource": "https://docs.djangoproject.com/en/stable/intro/"
    },
    "Tableau": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["Data connections", "Charts", "Dashboards", "Filters"],
        "resource": "https://www.tableau.com/learn/training"
    },
    "Deep Learning": {
        "level": "Intermediate",
        "duration": "3 weeks",
        "topics": ["Neural networks", "Backpropagation", "CNN", "Model training"],
        "resource": "https://www.tensorflow.org/tutorials"
    },
    "Nlp": {
        "level": "Intermediate",
        "duration": "2 weeks",
        "topics": ["Tokenization", "TF-IDF", "Text classification", "Text processing"],
        "resource": "https://www.nltk.org/"
    },
    "Tensorflow": {
        "level": "Intermediate",
        "duration": "3 weeks",
        "topics": ["Tensors", "Neural networks", "Training", "Model evaluation"],
        "resource": "https://www.tensorflow.org/tutorials"
    },
    "Scikit-Learn": {
        "level": "Intermediate",
        "duration": "2 weeks",
        "topics": ["Preprocessing", "Training", "Classification", "Evaluation"],
        "resource": "https://scikit-learn.org/stable/tutorial/index.html"
    },
    "Communication": {
        "level": "Beginner",
        "duration": "1 week",
        "topics": ["Speaking", "Presentation", "Listening", "Professional writing"],
        "resource": "https://www.coursera.org/articles/communication-skills"
    },
    "Problem Solving": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["Logical thinking", "Problem breakdown", "Practice exercises"],
        "resource": "https://www.hackerrank.com/domains/algorithms"
    },
    "Leadership": {
        "level": "Beginner",
        "duration": "2 weeks",
        "topics": ["Teamwork", "Decision making", "Planning", "Collaboration"],
        "resource": "https://www.coursera.org/articles/leadership-skills"
    }
}


def generate_roadmap(missing_skills):
    roadmap = []

    for skill in missing_skills:
        details = SKILL_RESOURCES.get(
            skill,
            {
                "level": "Beginner",
                "duration": "2 weeks",
                "topics": [
                    f"Introduction to {skill}",
                    f"Fundamentals of {skill}",
                    f"Practical exercises in {skill}"
                ],
                "resource": "https://www.google.com/search?q=free+" + skill.replace(" ", "+") + "+tutorial"
            }
        )

        roadmap.append({
            "skill": skill,
            "level": details["level"],
            "duration": details["duration"],
            "topics": details["topics"],
            "resource": details["resource"]
        })

    return roadmap
