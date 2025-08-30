from docx import Document
import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


doc = Document("C:\\Users\\tbhas\\Desktop\\Test_Resume.docx")

section_titles = {
    "summary": "PROFESSIONAL SUMMARY:",
    "skills": "TECHNICAL SKILLS:",
    "experience": "PROFESSIONAL EXPERIENCE:",
    # Add more if you have "projects", "education", etc.
}

section_data = {}
current_section = None

section_data = {}
current_section = None

for para in doc.paragraphs:
    text = para.text.strip()
    if text in section_titles.values():
        current_section = [k for k, v in section_titles.items() if v == text][0]
        section_data[current_section] = []
    elif current_section:
        section_data[current_section].append(text)

# Clean up
for k in section_data:
    section_data[k] = "\n".join(section_data[k]).strip()

# print(section_data['summary'])



from pydantic import BaseModel, Field
from typing import List

class SummaryUpdate(BaseModel):
    updated_summary_points: List[str] = Field(
        description="The improved, job-tailored professional summary as bullet points"
    )
from langchain_core.output_parsers import PydanticOutputParser

parser = PydanticOutputParser(pydantic_object=SummaryUpdate)


from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_template(
    """You are an expert resume editor.

Context:
---
PROFESSIONAL SUMMARY:
{summary}

JOB DESCRIPTION:
{job_desc}
---

Question: Update the professional summary so it best matches the job description. For each original point:
- If it matches the JD, keep or rewrite it for maximum relevance.
- If it does NOT match, remove it.
- If the JD asks for skills/experience I have that are missing, ADD a bullet (only if truthful).
- Always ensure the summary explicitly states that I have 12 years of industry experience.
- Write the summary in a highly professional, concise, and impactful style, using strong action verbs and focusing on measurable achievements and technical expertise. Use third-person voice and ensure all bullet points follow a consistent and polished format appropriate for a resume.
- Return the updated summary as bullet points, with each bullet on a new line, using a dash and a space (e.g., '- ...') at the start of each line. Do not include any extra text or explanations—only the bullet points, one per line.

Output ONLY as a JSON object with the field "updated_summary_points", which is a list of bullet points.
Example:
{{"updated_summary_points": ["First point...", "Second point..."]}}
"""



)


from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough

# # Your data
# summary_points = [
#     "10+ years of AI/ML experience across cloud, NLP, analytics platforms.",
#     "Expert in Python, SQL, Spark, Kafka, and real-time data processing.",
#     "Hands-on with LLMs, GenAI, RAG pipelines, LangChain, AutoGen.",
#     "Experience in healthcare analytics."
# ]
job_desc = """[Data Engineer with Gen AI Experience (Should have 11+ years exp) \n\nLocation : Charlotte, NC 28262 (Onsite)\nMode: Contract \n\nJD :\n\nLimited\n     experience with query optimization, indexing, and performance profiling.\n     No background in database scaling, migration, or high availability\n\nLittle\n     to no hands-on experience with ETL/ELT tools like Spark, Airflow, or dbt\n     or maintaining large-scale ETL systems\n\nNo\n     experience designing end-to-end or real-time data pipelines, event-driven\n     processing,\n\nLimited\n     experience with cloud data warehouses like Snowflake, Big Query, or\n     Redshift\n\nMinimal\n     focus on data lineage, metadata management, complex data transformation\n     and optimization techniques\n\nShould\n     have experience in python\n\nHands-on\n     working experience with Generative AI patterns and frameworks , LLM\n\nSound\n     knowledge of RAG \n\nBest Regards\n,\n\nSuryaTeja \n(Stephen)\n\n| Sr. Talent\nAquistion\n\n-- \n\nKeywords: artificial intelligence information technology North Carolina \nData Engineer with Gen AI - (Onsite) - Contract\ndsuryatej8@gmail.com]"""

# # Use '\n' to join bullets for prompt
# summary_block = "\n".join(f"- {line}" for line in summary_points)


chain = (
    RunnablePassthrough.assign(
        context=lambda x: section_data['summary'],
        question=lambda x: "Update my professional summary to best match the job description, only including points that match the JD or my actual experience. Return as JSON."
    )
    | prompt
    | ChatOpenAI(model="gpt-4o")   # or "gpt-3.5-turbo"
    | parser
)

# To run:
result = chain.invoke({"summary": section_data['summary'], "job_desc": job_desc})
# print(result.updated_summary_points


print(section_data['summary'])

with open("updated_professional_summary.txt", "w", encoding="utf-8") as f:
    for bullet in result.updated_summary_points:
        f.write(f"{bullet}\n")
        

file_path = "updated_professional_summary.txt"   # replace with your actual file name

# Step 1: Read all lines
with open(file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Step 2: Remove the last 3 lines
updated_lines = lines[:-2]

# Step 3: Write back updated content
with open(file_path, "w", encoding="utf-8") as f:
    f.writelines(updated_lines)

print("✅ Last 3 lines deleted and file updated successfully!")
