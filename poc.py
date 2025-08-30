import re
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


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

# expirience = section_data['experience'].split('Client: ')[1].split("Responsibilities:")[1]

# expirience=expirience.split(".")

exp_text = section_data['experience']  # you already build this

# 1) get the latest experience block (first "Client:" block)
m = re.search(r"(?ms)^Client:.*?(?=^Client:|\Z)", exp_text)
if not m:
    raise ValueError("Could not find a 'Client:' block in experience.")
latest_block = m.group(0).strip()

# 2) slice to the responsibilities area
idx = latest_block.lower().find("responsibilities:")
if idx == -1:
    raise ValueError("Could not find 'Responsibilities:' in latest block.")
resp_text = latest_block[idx + len("Responsibilities:"):].strip()

# 3) extract bullets by line markers (•, -, *)
bullets = re.findall(r"(?m)^(?:•|\-|\*)\s*(.+?)\s*$", resp_text)
# fallback: if no markers, treat each non-empty line as a bullet until the next section marker
if not bullets:
    lines = []
    for line in resp_text.splitlines():
        t = line.strip()
        if not t:
            continue
        if t.startswith(("Client:", "Company:", "Environment:", "Role:")):
            break
        lines.append(t)
    bullets = lines

# print("\n===== ORIGINAL LATEST EXPERIENCE BULLETS =====")
# for i, b in enumerate(bullets, 1):
#     print(f"{i:02d}. {b}")

# 4) per-bullet rewrite (keep original if no improvement)
llm = ChatOpenAI(model="gpt-4o", temperature=0.2)

bullet_prompt = ChatPromptTemplate.from_template(
    """You are an expert resume writer.

CURRENT BULLET:
"{bullet}"

JOB DESCRIPTION:
{job_desc}

Instructions:
- If this bullet already matches the JD or cannot be improved, return it EXACTLY AS IS.
- Otherwise, rewrite it concisely for stronger JD alignment (truthful, professional resume tone).
- Do NOT fabricate tools or claims.
Output ONLY the bullet text (no bullets, no quotes, no extra lines)."""
)

chain = bullet_prompt | llm | StrOutputParser()

job_desc = """[Data Engineer with Gen AI Experience (Should have 11+ years exp) \n\nLocation : Charlotte, NC 28262 (Onsite)\nMode: Contract \n\nJD :\n\nLimited\n     experience with query optimization, indexing, and performance profiling.\n     No background in database scaling, migration, or high availability\n\nLittle\n     to no hands-on experience with ETL/ELT tools like Spark, Airflow, or dbt\n     or maintaining large-scale ETL systems\n\nNo\n     experience designing end-to-end or real-time data pipelines, event-driven\n     processing,\n\nLimited\n     experience with cloud data warehouses like Snowflake, Big Query, or\n     Redshift\n\nMinimal\n     focus on data lineage, metadata management, complex data transformation\n     and optimization techniques\n\nShould\n     have experience in python\n\nHands-on\n     working experience with Generative AI patterns and frameworks , LLM\n\nSound\n     knowledge of RAG \n\nBest Regards\n,\n\nSuryaTeja \n(Stephen)\n\n| Sr. Talent\nAquistion\n\n-- \n\nKeywords: artificial intelligence information technology North Carolina \nData Engineer with Gen AI - (Onsite) - Contract\ndsuryatej8@gmail.com]"""

updated = []
for b in bullets:
    out = chain.invoke({"bullet": b, "job_desc": job_desc}).strip()
    updated.append(out if out else b)

# print("\n===== UPDATED LATEST EXPERIENCE BULLETS =====")
# for i, b in enumerate(updated, 1):
#     print(f"{i:02d}. {b}")

with open("updated_latest_experience.txt", "w", encoding="utf-8") as f:
    for bullet in enumerate(updated, 1):
        bullet = bullet[-1]
        f.write(f"{bullet}\n")

file_path = "updated_latest_experience.txt"   # replace with your actual file name

# Step 1: Read all lines
with open(file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Step 2: Remove the last 3 lines
updated_lines = lines[:-3]

# Step 3: Write back updated content
with open(file_path, "w", encoding="utf-8") as f:
    f.writelines(updated_lines)

print("✅ Last 3 lines deleted and file updated successfully!")
