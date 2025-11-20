import base64
from email.mime.text import MIMEText
from typing import List, Optional, Type

from googleapiclient.discovery import build
from langchain.tools import BaseTool
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate

from utils.auth import get_gmail_credentials

# --- Tool Input Schemas ---

class SendEmailInput(BaseModel):
    to: str = Field(description="The recipient's email address.")
    subject: str = Field(description="The subject of the email.")
    body: str = Field(description="The body content of the email.")

class ReadEmailsInput(BaseModel):
    max_results: int = Field(default=5, description="The maximum number of recent emails to retrieve.")

class SummarizeEmailInput(BaseModel):
    email_content: str = Field(description="The content of the email to summarize.")

# --- Tool Implementations ---

class SendEmailTool(BaseTool):
    name = "send_email"
    description = "Sends an email using the user's Gmail account."
    args_schema: Type[BaseModel] = SendEmailInput

    def _run(self, to: str, subject: str, body: str):
        try:
            creds = get_gmail_credentials()
            service = build('gmail', 'v1', credentials=creds)

            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            message_body = {'raw': raw_message}
            service.users().messages().send(userId='me', body=message_body).execute()
            return f"Email sent successfully to {to}."
        except Exception as e:
            return f"Error sending email: {e}"

class ReadEmailsTool(BaseTool):
    name = "read_recent_emails"
    description = "Reads the most recent emails from the user's inbox."
    args_schema: Type[BaseModel] = ReadEmailsInput

    def _run(self, max_results: int = 5):
        try:
            creds = get_gmail_credentials()
            service = build('gmail', 'v1', credentials=creds)

            results = service.users().messages().list(userId='me', labelIds=['INBOX'], maxResults=max_results).execute()
            messages = results.get('messages', [])

            if not messages:
                return "No emails found."

            email_list = []
            for msg in messages:
                txt = service.users().messages().get(userId='me', id=msg['id']).execute()
                payload = txt['payload']
                headers = payload['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), "No Subject")
                sender = next((h['value'] for h in headers if h['name'] == 'From'), "Unknown Sender")
                snippet = txt.get('snippet', '')
                email_list.append(f"From: {sender}, Subject: {subject}, Snippet: {snippet}")

            return "\n".join(email_list)
        except Exception as e:
            return f"Error reading emails: {e}"

class SummarizeEmailTool(BaseTool):
    name = "summarize_email_content"
    description = "Summarizes the content of an email using an LLM."
    args_schema: Type[BaseModel] = SummarizeEmailInput

    def _run(self, email_content: str):
        try:
            llm = ChatOpenAI(
                model="deepseek-chat", 
                temperature=0,
                api_key=os.getenv("DEEPSEEK_API_KEY"),
                base_url="https://api.deepseek.com"
            )
            prompt = PromptTemplate.from_template(
                "Please summarize the following email content concisely:\n\n{email_content}"
            )
            chain = prompt | llm
            summary = chain.invoke({"email_content": email_content})
            return summary.content
        except Exception as e:
            return f"Error summarizing email: {e}"

class ExtractScheduleFromEmailTool(BaseTool):
    name = "extract_schedule_from_email"
    description = "Extracts schedule information (event title, time, location, participants) from email content using an LLM."
    args_schema: Type[BaseModel] = SummarizeEmailInput

    def _run(self, email_content: str):
        try:
            llm = ChatOpenAI(
                model="deepseek-chat", 
                temperature=0,
                api_key=os.getenv("DEEPSEEK_API_KEY"),
                base_url="https://api.deepseek.com"
            )
            prompt = PromptTemplate.from_template(
                "Extract the following schedule details from the email content: Event Title, Start Time, End Time, Location, Participants. "
                "Format the output as a JSON string. If information is missing, use null.\n\nEmail Content:\n{email_content}"
            )
            chain = prompt | llm
            result = chain.invoke({"email_content": email_content})
            return result.content
        except Exception as e:
            return f"Error extracting schedule: {e}"

# Export tools list
email_tools = [SendEmailTool(), ReadEmailsTool(), SummarizeEmailTool(), ExtractScheduleFromEmailTool()]
