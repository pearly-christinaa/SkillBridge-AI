
import requests
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def scrape_career_articles():

    url = "https://www.geeksforgeeks.org/videos/tag/career-guidance/"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    keywords = [
        "career", "resume", "interview",
        "job", "roadmap", "placement",
        "python", "data science"
    ]

    unwanted_labels = (
        "Interview|Job|career-guidance|tech-tips|"
        "DSA|Data Structures"
    )

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        articles = []
        seen_urls = set()

        for link in soup.find_all("a", href=True):

            raw_title = link.get_text(" ", strip=True)

            parts = [
                part.strip()
                for part in raw_title.split("|")
                if part.strip()
            ]

            title = ""

            for part in parts:
                if "..." in part:
                    title = part.split("...", 1)[1].strip()
                    break

            if not title:
                title = link.get("title", "").strip()

            # Remove dates, durations and unwanted metadata
            title = re.sub(
                r"^\d{2}:\d{2}\s+",
                "",
                title
            )

            title = re.sub(
                r"^\d{2}/\d{2}/\d{4}\s*",
                "",
                title
            )

            title = re.sub(
                rf"\s+(?:{unwanted_labels})(?:\s*,.*)?$",
                "",
                title,
                flags=re.IGNORECASE
            )

            title = title.strip(" |,-")

            article_url = urljoin(
                url,
                link["href"]
            )

            if (
                len(title) > 10
                and any(
                    word in title.lower()
                    for word in keywords
                )
                and "geeksforgeeks.org" in article_url
                and article_url not in seen_urls
            ):

                articles.append({
                    "title": title,
                    "url": article_url
                })

                seen_urls.add(article_url)

        return articles[:10]

    except requests.RequestException as error:

        print("Web scraping error:", error)

        return []
