from docx import Document
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser


load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


doc = Document("Bhaskar AIML Engineer.docx")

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

expirience = section_data['experience'].split('Client: ')[1].split("Responsibilities:")[1]

expirience=expirience.split(".")
# print(len(expirience.split(".")))

# for x in expirience.split("."):
#     print(x)



from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_template(
    """You are an expert resume writer.

Context:
---
CURRENT BULLET: "{bullet}"
JOB DESCRIPTION:
{job_desc}
---

Instruction: 
- If the bullet matches the JD or cannot be improved for relevance/professionalism, **return it exactly as is**.
- If it can be improved for the JD, rewrite for maximum relevance and professionalism.
- Do NOT fabricate experience or skills not present in the bullet or JD.

Output ONLY the improved bullet point or the original unchanged bullet point. Never return an empty string."""
)

job_desc = """[Data Engineer with Gen AI Experience (Should have 11+ years exp) \n\nLocation : Charlotte, NC 28262 (Onsite)\nMode: Contract \n\nJD :\n\nLimited\n     experience with query optimization, indexing, and performance profiling.\n     No background in database scaling, migration, or high availability\n\nLittle\n     to no hands-on experience with ETL/ELT tools like Spark, Airflow, or dbt\n     or maintaining large-scale ETL systems\n\nNo\n     experience designing end-to-end or real-time data pipelines, event-driven\n     processing,\n\nLimited\n     experience with cloud data warehouses like Snowflake, Big Query, or\n     Redshift\n\nMinimal\n     focus on data lineage, metadata management, complex data transformation\n     and optimization techniques\n\nShould\n     have experience in python\n\nHands-on\n     working experience with Generative AI patterns and frameworks , LLM\n\nSound\n     knowledge of RAG \n\nBest Regards\n,\n\nSuryaTeja \n(Stephen)\n\n| Sr. Talent\nAquistion\n\n-- \n\nKeywords: artificial intelligence information technology North Carolina \nData Engineer with Gen AI - (Onsite) - Contract\ndsuryatej8@gmail.com]"""

# Process all bullets
updated_bullets = []
for bullet in expirience:
    result = (
        prompt
        | ChatOpenAI(model="gpt-4o")
        | StrOutputParser()
    ).invoke({"bullet": bullet.strip(), "job_desc": job_desc})
    if result.strip():  # Only keep non-empty lines
        updated_bullets.append(result.strip())

print(len(updated_bullets))




with open("updated_latest_experience.txt", "w", encoding="utf-8") as f:
    for bullet in updated_bullets:
        f.write(f"{bullet}\n")
    # f.write(result.updated_latest_experience)




# from pydantic import BaseModel, Field
# from typing import List

# from langchain_core.prompts import ChatPromptTemplate
# prompt = ChatPromptTemplate.from_template(
#     """You are an expert resume editor.

# Context:
# ---
# LATEST PROFESSIONAL EXPERIENCE:
# {latest_exp}

# JOB DESCRIPTION:
# {job_desc}
# ---

# Question: Update ONLY the latest professional experience block so every bullet point is maximally relevant to the job description. For each responsibility:
# - Rewrite it to emphasize alignment with the job description, including relevant keywords and technologies (truthfully).
# - Remove weak/irrelevant bullets, and add any important but truthful details that match the JD.
# - Do NOT fabricate experience. Do not change previous roles.
# - Keep the formatting as "Client: ...", "Role: ...", and bullet points.

# Return ONLY as a JSON object:
# {{"updated_latest_experience": "Full rewritten block, ready to paste into the resume"}}
# """
# )



# class LatestExperienceUpdate(BaseModel):
#     updated_latest_experience: str

# from langchain_core.output_parsers import PydanticOutputParser
# latest_exp_parser = PydanticOutputParser(pydantic_object=LatestExperienceUpdate)

# job_desc = """[Data Engineer with Gen AI Experience (Should have 11+ years exp) \n\nLocation : Charlotte, NC 28262 (Onsite)\nMode: Contract \n\nJD :\n\nLimited\n     experience with query optimization, indexing, and performance profiling.\n     No background in database scaling, migration, or high availability\n\nLittle\n     to no hands-on experience with ETL/ELT tools like Spark, Airflow, or dbt\n     or maintaining large-scale ETL systems\n\nNo\n     experience designing end-to-end or real-time data pipelines, event-driven\n     processing,\n\nLimited\n     experience with cloud data warehouses like Snowflake, Big Query, or\n     Redshift\n\nMinimal\n     focus on data lineage, metadata management, complex data transformation\n     and optimization techniques\n\nShould\n     have experience in python\n\nHands-on\n     working experience with Generative AI patterns and frameworks , LLM\n\nSound\n     knowledge of RAG \n\nBest Regards\n,\n\nSuryaTeja \n(Stephen)\n\n| Sr. Talent\nAquistion\n\n-- \n\nKeywords: artificial intelligence information technology North Carolina \nData Engineer with Gen AI - (Onsite) - Contract\ndsuryatej8@gmail.com]"""


# from langchain_openai import ChatOpenAI
# from langchain_core.runnables import RunnablePassthrough
# chain = (
#     RunnablePassthrough.assign(
#         context=lambda x: section_data['experience'],
#         question=lambda x: "Update my latest professional experience to best match the job description. Return as JSON."
#     )
#     | prompt
#     | ChatOpenAI(model="gpt-4o")
#     | latest_exp_parser
# )

# result = chain.invoke({"latest_exp": section_data['experience'], "job_desc": job_desc})

# with open("updated_latest_experience.txt", "w", encoding="utf-8") as f:
#     f.write(result.updated_latest_experience)

