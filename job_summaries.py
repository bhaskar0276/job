from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
import json, os 

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# --- Load scraped jobs ---
with open("jobs_data.json", "r", encoding="utf-8") as f:
    jobs_data = json.load(f)


# --- Setup LLM ---
llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

# --- Output Schema: add email + summary ---
# response_schemas = [
#     ResponseSchema(name="email", description="Official recruiter or contact email extracted from the job description."),
#     ResponseSchema(name="summary", description="Summarized job description in bullet points, focusing on responsibilities and required skills."),
# ]

response_schemas = [
    ResponseSchema(name="email", description="The contact email mentioned in the job post."),
    ResponseSchema(name="recruiter_name", description="The name of the recruiter if mentioned, else empty string."),
    ResponseSchema(name="summary", description="Bullet point summary of the job description."),
]

output_parser = StructuredOutputParser.from_response_schemas(response_schemas)
format_instructions = output_parser.get_format_instructions()
escaped = format_instructions.replace("{", "{{").replace("}", "}}")



prompt = ChatPromptTemplate.from_template(
    """
You are a job analysis assistant.

Given a job title and full job description:
- Extract the **contact email** if available.
- Extract the **recruiter's name** if mentioned (e.g., 'Hi, I'm John from XYZ').
- Summarize the job into **clear bullet points** for quick understanding.

Job Title: {job_title}
Job Description: {job_description}

Return JSON exactly as:
""" + escaped
)


# --- Chain ---
chain = prompt | llm | output_parser

# --- Run over each job ---

# --- Process & Save Results ---
results = []

for job in jobs_data:
    result = chain.invoke({
        "job_title": job["title"],
        "job_description": job["description"]
    })

    result_record = {
        "job_id": job["job_id"],
        "title": job["title"],
        "url": job["url"],
        "email": result.get("email", ""),
        "summary": result.get("summary", ""),
        "recruiter_name": result.get("recruiter_name", "")
    }

    results.append(result_record)

# --- Save to JSON file ---
with open("job_summaries.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("✅ Saved extracted data to job_summaries.json")