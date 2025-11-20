import os
import sys
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.getcwd())

load_dotenv()

from tools.calendar_tools import calendar_tools, CreateEventTool

def verify_timezone_fix():
    print("Verifying timezone fix...")
    
    # Instantiate the tool
    tool = CreateEventTool()
    
    # Check if time_zone is in the schema
    schema = tool.args_schema.schema()
    props = schema.get('properties', {})
    
    if 'time_zone' in props:
        print("SUCCESS: 'time_zone' field found in CreateEventInput schema.")
        print(f"Default value: {props['time_zone'].get('default')}")
    else:
        print("FAILURE: 'time_zone' field NOT found in CreateEventInput schema.")
        
    # We won't actually create an event to avoid spamming the user's calendar,
    # but we've verified the code structure and default value.
    # If we wanted to test execution, we would need to mock the API or create a real event.
    # Given the user's complaint was about the time shift, seeing the default="Asia/Hong_Kong" 
    # and the code using it in _run is strong evidence.

if __name__ == "__main__":
    verify_timezone_fix()
