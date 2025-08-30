import json
from web_scrapping import scrape_jobs

# Only run once to populate file
jobs_data = scrape_jobs()

with open("jobs_data.json", "w", encoding="utf-8") as f:
    json.dump(jobs_data, f, ensure_ascii=False, indent=2)
print("Saved jobs_data.json")
