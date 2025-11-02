import json
import os
import logging

# Setup logging to display messages on the console
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def read_raw_issues(project):
    jsonl_path = os.path.join("output", f"{project}_raw.jsonl")
    json_path = os.path.join("output", f"{project}_raw.json")

    if os.path.exists(jsonl_path):
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue  
                try:
                    yield json.loads(line)  # convert JSON string to Python dictionary
                except Exception as e:
                    logger.warning(f"Skipping invalid JSON line: {e}")
                    continue

    # If JSON file exists 
    elif os.path.exists(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                issues = json.load(f)
        except Exception as e:
            logger.error(f"Could not read {json_path}: {e}")
            return

        for issue in issues:
            yield issue

    else:
        logger.info(f"No raw file found for {project}")
        return


def transform_project(project):
    output_path = os.path.join("output", f"{project}_clean.jsonl")
    count = 0  
    with open(output_path, "w", encoding="utf-8") as out_file:
        for issue in read_raw_issues(project):
            fields = issue.get("fields", {})

            # Extract important details from the issue
            clean_issue = {
                "id": issue.get("key", ""),
                "title": fields.get("summary", ""),
                "status": fields.get("status", {}).get("name", ""),
                "project": fields.get("project", {}).get("key", project),
                "reporter": (fields.get("reporter") or {}).get("displayName", ""),
                "assignee": (fields.get("assignee") or {}).get("displayName", ""),
                "labels": fields.get("labels", []),
                "priority": (fields.get("priority") or {}).get("name", ""),
                "created": fields.get("created", ""),
                "updated": fields.get("updated", ""),
                "description": fields.get("description", "") or "",
                "comments": [c.get("body", "") for c in issue.get("comments", [])],

                # Some useful derived info for later tasks
                "derived_tasks": {
                    "summarization_prompt": f"Summarize this issue: {fields.get('summary', '')}",
                    "qna_prompt": "Q: What is this issue about?\nA:",
                    "classification_label": (fields.get("issuetype") or {}).get("name", "")
                }
            }

            # Write cleaned issue as one JSON line
            out_file.write(json.dumps(clean_issue, ensure_ascii=False) + "\n")
            count += 1

    logger.info(f"Transformed {count} issues for project {project} → saved to {output_path}")


if __name__ == "__main__":
    projects = ["SPARK", "HADOOP", "KAFKA"]

    print("Starting transformation process...")
    for project in projects:
        transform_project(project)
    print("All projects transformed successfully!")
