# Apache Jira Data Scraper

A robust data pipeline that extracts issue data from Apache's Jira instance and transforms it into a structured JSONL corpus optimized for LLM training. The system handles network failures, rate limits, and data inconsistencies while maintaining efficiency and fault tolerance.

## Architecture Overview

### Components
1. **Scraper** (`scraper.py`)
   - Implements paginated data collection from Jira REST API
   - Streams issues and comments to disk to minimize memory usage
   - Uses checkpoint system for resumable operations
   - Handles rate limits and network failures gracefully

2. **Transformer** (`transformer.py`)
   - Converts raw Jira data into clean, consistent JSONL format
   - Handles data inconsistencies and missing fields
   - Generates derived tasks for LLM training
   - Supports both streaming and batch processing

3. **Utilities** (`utils.py`)
   - Implements robust HTTP requests with retries
   - Manages checkpoint persistence
   - Provides logging and error handling infrastructure

## Project Overview

This project:
1. Downloads issue data from Apache's Jira (like bug reports and feature requests)
2. Saves all the data nicely organized
3. Turns it into a format that's perfect for training AI

I chose these three Apache projects to work with:
- SPARK
- HADOOP
- KAFKA

## How to Set Up the Project 🛠️

1. First, make sure you have Python installed on your computer
2. Open PowerShell and follow these steps:

```powershell
# Step 1: Create a virtual environment (optional but recommended!)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Step 2: Install the required packages
pip install -r requirements.txt
```

## How to Run the Project 🏃‍♂️

```powershell
# Step 1: Run the scraper to collect data
python scraper.py

# Step 2: Run the transformer to clean the data
python transformer.py
```

Want to do a quick test first? You can limit how much data it collects:
```powershell
# This will only collect a few pages of data
$env:MAX_PAGES = "5"
python scraper.py
```

## Where to Find the Results 📁

After running the project, you'll find your files in the `output` folder:
- `SPARK_clean.jsonl` - Clean Spark project data
- `HADOOP_clean.jsonl` - Clean Hadoop project data
- `KAFKA_clean.jsonl` - Clean Kafka project data

## Cool Features I Added 🌟

1. **Smart Resume**: If the program stops, it remembers where it left off!
2. **Error Handling**: Deals with network problems automatically
3. **Rate Limiting**: Respects Jira's API limits
4. **Clean Data**: Organizes everything neatly
5. **Progress Tracking**: Shows you what's happening while it works

## What's in the Data? 📊

Each issue in the output files includes:
- Issue ID (like "SPARK-123")
- Title
- Status (Open, Closed, etc.)
- Who reported it
- Who's assigned to it
- Labels
- Priority
- When it was created and updated
- Description
- Comments
- AI training prompts



## Want to Help Improve This? 🤝

Feel free to suggest improvements or report any problems you find!

