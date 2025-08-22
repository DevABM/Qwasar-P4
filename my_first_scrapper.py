import requests
from bs4 import BeautifulSoup
import csv
import io
import re

# Part 0: Request
def request_github_trending(url):
    return requests.get(url)

# Part 1: Extract
def extract(page):
    # page is a Response, so use .text
    soup = BeautifulSoup(page.text, "html.parser")
    return soup.find_all("article", class_="Box-row")

# Part 2: Transform
def transform(html_repos):
    data = []
    for row in html_repos[:25]:  # take TOP 25
        # repo link
        link = row.find("h2").find("a") if row.find("h2") else None
        if not link:
            link = row.find("a", href=re.compile(r"^/[^/]+/[^/]+$"))
        if not link:
            continue
        parts = [p.strip() for p in link.get_text(strip=True).split("/")]
        if len(parts) == 2:
            owner, repo = parts
        else:
            owner, repo = parts[0], parts[-1]

        # stars
        stars_tag = row.find("a", href=re.compile("stargazers"))
        stars_text = stars_tag.get_text(strip=True).replace(",", "") if stars_tag else "0"
        if "k" in stars_text.lower():
            stars = int(float(stars_text.lower().replace("k", "")) * 1000)
        else:
            stars = int(stars_text) if stars_text.isdigit() else 0

        data.append({
            "developer": owner,
            "repository_name": repo,
            "nbr_stars": stars
        })
    return data

# Part 3: Format
def format(repositories_data):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["Developer", "Repository Name", "Number of Stars"])
    for r in repositories_data:
        writer.writerow([r["developer"], r["repository_name"], r["nbr_stars"]])
    return output.getvalue()


if __name__ == "__main__":
    url = "https://storage.googleapis.com/qwasar-public/track-ds/trending_14_06_2022"
    response = request_github_trending(url)
    repos_html = extract(response)
    repos_data = transform(repos_html)
    print(format(repos_data))
