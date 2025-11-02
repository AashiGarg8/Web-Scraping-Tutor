import os
import json
import time
import logging
from utils import safe_get, load_checkpoint, save_checkpoint, RetryAfterError

# Setting up logging 
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Url for jira api
BASE_URL = "https://issues.apache.org/jira/rest/api/2"


MAX_RESULTS = int(os.getenv("MAX_RESULTS", "50")) 
MAX_PAGES = int(os.getenv("MAX_PAGES", "0"))  


def fetch_issues_page(project, start, max_res=MAX_RESULTS):

    jql = f"project={project}"
    url = f"{BASE_URL}/search"
    params = {
        "jql": jql,
        "startAt": start,
        "maxResults": max_res,
        "fields": "summary,description,reporter,assignee,status,labels,issuetype,created,updated,priority,project"
    }

    logger.info(f"Requesting issues for {project} from index {start}")
    response = safe_get(url, params=params)
    return response.json()


def fetch_comments(issue_key):
    url = f"{BASE_URL}/issue/{issue_key}/comment"
    res = safe_get(url)
    comments = res.json().get("comments", [])
    return comments


def ensure_output_dir():
    if not os.path.exists("output"):
        os.makedirs("output")
        print("Created output folder")


def append_issues_to_file(proj, issues):
    output_path = os.path.join("output", f"{proj}_raw.jsonl")

    with open(output_path, "a", encoding="utf-8") as file:
        for issue in issues:
            file.write(json.dumps(issue, ensure_ascii=False) + "\n")
        file.flush()
        os.fsync(file.fileno())
    print(f"Saved {len(issues)} issues for {proj}")


def scrape_project(project):
    ensure_output_dir()

    # Load checkpoint
    checkpoint = load_checkpoint()
    start = checkpoint.get(project, 0)

    logger.info(f"Starting scraping for {project} from start index {start}")
    print(f"Scraping started for {project} ")

    page_count = 0

    while True:
        try:
            data = fetch_issues_page(project, start)
        except RetryAfterError as e:
            logger.warning(f"Stopping for now. Message: {e}")
            checkpoint[project] = start
            save_checkpoint(checkpoint)
            break
        except Exception as e:
            logger.error(f"Error while fetching issues for {project}: {e}")
            checkpoint[project] = start
            save_checkpoint(checkpoint)
            break

        issues = data.get("issues", [])
        if not issues:
            logger.info(f"No more issues found {project}. Finished scraping.")
            print(f"No issues left.{project}")
            break

        # Fetch comments for each issue
        for issue in issues:
            issue_key = issue.get("key")
            if not issue_key:
                continue

            try:
                comments = fetch_comments(issue_key)
                issue["comments"] = comments
            except Exception as e:
                logger.warning(f"Could not fetch comments for {issue_key}: {e}")
                issue["comments"] = []

        
        append_issues_to_file(project, issues)

        # Update checkpoint
        start += len(issues)
        checkpoint[project] = start
        save_checkpoint(checkpoint)

        page_count += 1
        if MAX_PAGES and page_count >= MAX_PAGES:
            logger.info(f"Reached MAX_PAGES ({MAX_PAGES}). Stopping early for testing.")
            break

        time.sleep(1)

    logger.info(f"Finished scraping {project}. Final index saved as {start}")
    print(f"Completed {project}! Total pages: {page_count}\n")


if __name__ == "__main__":
    projects = ["SPARK", "HADOOP", "KAFKA"]

    print("Apache JIRA Scraper")
    for project_name in projects:
        scrape_project(project_name)
    print("All projects scraped")
