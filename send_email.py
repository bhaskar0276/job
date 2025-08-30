from re import sub
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from email.message import EmailMessage
import smtplib
import os,json
from email.utils import formataddr
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from pydantic import BaseModel  # not from langchain_core.pydantic_v1



from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def send_test_email(subject,message):
    msg = EmailMessage()
    msg["From"] = formataddr((os.getenv("FROM_NAME"), os.getenv("FROM_EMAIL")))
    # msg["From"] = os.getenv('FROM_EMAIL')
    to_email = os.getenv("TO_EMAIL")
    cc_email = os.getenv("CC_EMAIL")
    msg["To"] = to_email
    msg["Cc"] = cc_email
    msg["Subject"] = subject


    # msg.set_content("Hi there,\n\nThis is a test email sent from your Colab script using Gmail SMTP.\n\n– Your bot 😊")
    msg.set_content(message)

    resume_path = r"Bhaskar AIops.pdf"  # <-- path to your resume file
    with open(resume_path, "rb") as f:
        resume_data = f.read()
        resume_name = os.path.basename(resume_path)
        msg.add_attachment(resume_data, maintype="application", subtype="pdf", filename=resume_name)


    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ["SMTP_PORT"])) as s:
        s.starttls()
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.send_message(msg)
        print("✅ Test email sent successfully.")


# 1. Define output schema
response_schemas = [
    ResponseSchema(name="subject", description="The subject line of the email."),
    ResponseSchema(name="body", description="The full body of the email in plain text.")
]

# 2. Parser
output_parser = StructuredOutputParser.from_response_schemas(response_schemas)
format_instructions = output_parser.get_format_instructions()

# 3. Fix curly braces in format_instructions
escaped_instructions = format_instructions.replace("{", "{{").replace("}", "}}")

# 4. Prompt with embedded format
prompt = ChatPromptTemplate.from_template(f"""
You are writing a job application email. Use the following inputs to generate a concise, professional email in 3 short paragraphs.

Inputs:
- Job Title: {{job_title}}
- Recruiter Name: {{recruiter_name}}
- Location: {{location}}
- Job Description: {{job_description}}
- Name: {{name}}
- Background: {{background}}
- Email: {{email}}
- Phone: {{phone}}

Instructions:
- Subject should include the job title and location
- Email body must have 3 clear, short paragraphs with line breaks:
    1. Express interest in the role and connect experience to job title
    2. Highlight technical background and relevant strengths briefly
    3. Mention you're a U.S. Green Card holder, open only to C2C opportunities, and available to connect
- Keep total word count under 180
- Return in this format:
{escaped_instructions}
""")

# 5. Build chain
llm = ChatOpenAI(model="gpt-4")
chain = prompt | llm | output_parser


with open("job_summaries.json", "r", encoding="utf-8") as f:
    summary_jobs = json.load(f)

for job in summary_jobs:
    if job.get("email"):
        job_description = job.get("summary", "")
        result = chain.invoke({
            "job_title": job["title"],
            "recruiter_name": job.get("recruiter_name", "Hiring Manager"),
            "location": job.get("location", "N/A"),
            "job_description": job_description,
            "name": "Bhaskar Reddy Thavva",
            "background": "AI/ML Engineer with 8+ years in NLP, LLMs, and vector search with LangChain and MLOps pipelines.",
            "email": os.getenv("FROM_EMAIL"),
            "phone": "(617) 858-6920"
        })


        send_test_email(result["subject"], result["body"])
    else:
        print(f"❌ No email found for job: {job['title']}")







