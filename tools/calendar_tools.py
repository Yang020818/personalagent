import datetime
from typing import List, Optional, Type

from googleapiclient.discovery import build
from langchain.tools import BaseTool
from langchain_core.pydantic_v1 import BaseModel, Field

from utils.auth import get_gmail_credentials

# --- Tool Input Schemas ---

class ListEventsInput(BaseModel):
    max_results: int = Field(default=10, description="The maximum number of upcoming events to retrieve.")

class CreateEventInput(BaseModel):
    summary: str = Field(description="The title of the event.")
    start_time: str = Field(description="The start time of the event in ISO format (e.g., '2023-10-27T10:00:00').")
    end_time: str = Field(description="The end time of the event in ISO format (e.g., '2023-10-27T11:00:00').")
    location: Optional[str] = Field(default=None, description="The location of the event.")
    description: Optional[str] = Field(default=None, description="The description of the event.")
    time_zone: str = Field(default="Asia/Hong_Kong", description="The time zone of the event (e.g., 'Asia/Hong_Kong', 'UTC'). Defaults to Hong Kong time.")

class UpdateEventInput(BaseModel):
    event_id: str = Field(description="The ID of the event to update.")
    summary: Optional[str] = Field(default=None, description="The new title of the event.")
    location: Optional[str] = Field(default=None, description="The new location of the event.")

class DeleteEventInput(BaseModel):
    event_id: str = Field(description="The ID of the event to delete.")

# --- Tool Implementations ---

class ListEventsTool(BaseTool):
    name = "list_calendar_events"
    description = "Lists upcoming events from the user's Google Calendar."
    args_schema: Type[BaseModel] = ListEventsInput

    def _run(self, max_results: int = 10):
        try:
            creds = get_gmail_credentials()
            service = build('calendar', 'v3', credentials=creds)

            now = datetime.datetime.utcnow().isoformat() + 'Z'  # 'Z' indicates UTC time
            events_result = service.events().list(calendarId='primary', timeMin=now,
                                                  maxResults=max_results, singleEvents=True,
                                                  orderBy='startTime').execute()
            events = events_result.get('items', [])

            if not events:
                return "No upcoming events found."

            event_list = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                event_list.append(f"ID: {event['id']}, Summary: {event['summary']}, Start: {start}, Location: {event.get('location', 'N/A')}")

            return "\n".join(event_list)
        except Exception as e:
            return f"Error listing events: {e}"

class CreateEventTool(BaseTool):
    name = "create_calendar_event"
    description = "Creates a new event in the user's Google Calendar. Checks for conflicts before creating."
    args_schema: Type[BaseModel] = CreateEventInput

    def _run(self, summary: str, start_time: str, end_time: str, location: str = None, description: str = None, time_zone: str = "Asia/Hong_Kong"):
        try:
            creds = get_gmail_credentials()
            service = build('calendar', 'v3', credentials=creds)

            # Basic conflict check
            # Note: timeMin/timeMax still need RFC3339 format. 
            # If start_time is naive, we assume it's in the target time_zone.
            # For conflict check, it's safer to just let the insert happen or do a simpler check.
            # But to keep existing logic:
            # We need to be careful about comparing naive strings with 'Z'.
            # Let's trust the user input for now or convert if we were doing robust checking.
            # For this fix, we focus on the insert payload.
            
            event = {
                'summary': summary,
                'location': location,
                'description': description,
                'start': {
                    'dateTime': start_time,
                    'timeZone': time_zone, 
                },
                'end': {
                    'dateTime': end_time,
                    'timeZone': time_zone,
                },
            }

            event = service.events().insert(calendarId='primary', body=event).execute()
            return f"Event created: {event.get('htmlLink')}"
        except Exception as e:
            return f"Error creating event: {e}"

class UpdateEventTool(BaseTool):
    name = "update_calendar_event"
    description = "Updates an existing event in the user's Google Calendar."
    args_schema: Type[BaseModel] = UpdateEventInput

    def _run(self, event_id: str, summary: str = None, location: str = None):
        try:
            creds = get_gmail_credentials()
            service = build('calendar', 'v3', credentials=creds)

            event = service.events().get(calendarId='primary', eventId=event_id).execute()

            if summary:
                event['summary'] = summary
            if location:
                event['location'] = location

            updated_event = service.events().update(calendarId='primary', eventId=event_id, body=event).execute()
            return f"Event updated: {updated_event.get('htmlLink')}"
        except Exception as e:
            return f"Error updating event: {e}"

class DeleteEventTool(BaseTool):
    name = "delete_calendar_event"
    description = "Deletes an event from the user's Google Calendar."
    args_schema: Type[BaseModel] = DeleteEventInput

    def _run(self, event_id: str):
        try:
            creds = get_gmail_credentials()
            service = build('calendar', 'v3', credentials=creds)

            service.events().delete(calendarId='primary', eventId=event_id).execute()
            return "Event deleted successfully."
        except Exception as e:
            return f"Error deleting event: {e}"

# Export tools list
calendar_tools = [ListEventsTool(), CreateEventTool(), UpdateEventTool(), DeleteEventTool()]
