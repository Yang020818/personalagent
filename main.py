import os
import logging
from datetime import datetime
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import AIMessage, HumanMessage

# Import tools
from tools.email_tools import email_tools
from tools.calendar_tools import calendar_tools
from tools.weather_tools import weather_tools
from tools.itinerary_tools import itinerary_tools

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    load_dotenv()
    
    # Check for API keys
    required_keys = ["DEEPSEEK_API_KEY", "OPENWEATHERMAP_API_KEY", "AMAP_API_KEY"]
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    if missing_keys:
        logger.error(f"Missing environment variables: {', '.join(missing_keys)}")
        print("Please check your .env file.")
        return

    logger.info("Initializing Personal Assistant Agent...")
    print("Initializing Personal Assistant Agent...")

    # Initialize LLM
    llm = ChatOpenAI(
        model="deepseek-chat", 
        temperature=0,
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com"
    )

    # Load Tools
    tools = [] 
    tools.extend(email_tools)
    tools.extend(calendar_tools)
    tools.extend(weather_tools)
    tools.extend(itinerary_tools)

    # Create Agent
    # Define prompt locally to avoid langchainhub dependency
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    system_prompt = f"""You are a smart personal assistant with access to the following modules:

Current Date and Time: {current_time}

1.  **Email Management**:
    -   Use `read_recent_emails` to check for new messages.
    -   Use `send_email` to compose and send emails.
    -   Use `summarize_email_content` when the user asks for a summary of an email.
    -   Use `extract_schedule_from_email` when an email contains event details that need to be put on the calendar.

2.  **Schedule Management (Google Calendar)**:
    -   Use `list_calendar_events` to check the user's schedule.
    -   Use `create_calendar_event` to add new meetings or appointments.
    -   Use `update_calendar_event` to change existing events.
    -   Use `delete_calendar_event` to remove events.
    -   **IMPORTANT**: When creating events, ensure the YEAR is correct (currently {current_time.split('-')[0]}). Do not assume it's a previous year.

3.  **Weather**:
    -   Use `get_weather` to check current weather or forecasts. If the user mentions a future date, provide the date to the tool.

4.  **Itinerary Planning**:
    -   **IMPORTANT**: The route planning and POI search tools require **coordinates** (longitude,latitude), NOT place names.
    -   Use `geocode_address` FIRST to convert any place names (e.g., "Kennedy Town", "Mong Kok") into coordinates.
    -   Once you have the coordinates, use `plan_route` for travel directions.
    -   Use `search_nearby_pois` to find places near a location (requires coordinates).

**General Rules**:
-   Always check the chat history for context.
-   If a user's request is ambiguous, ask for clarification before calling a tool.
-   **Chain of Thought**: When a user asks for a route, your thought process should be:
    1.  Identify origin and destination names.
    2.  Call `geocode_address` for the origin.
    3.  Call `geocode_address` for the destination.
    4.  Call `plan_route` using the coordinates obtained from steps 2 and 3.
-   You can use multiple tools in sequence to solve a complex task.
-   **Fallback**: If the user's input does not require any of the above tools, engage in normal, helpful conversation. Do not restrict yourself to only using tools.
"""

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    
    agent = create_openai_tools_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

    logger.info("Agent ready!")
    print("Agent ready! (Type 'exit' to quit)")
    
    chat_history = []
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        
        try:
            logger.info(f"User Input: {user_input}")
            response = agent_executor.invoke({
                "input": user_input,
                "chat_history": chat_history
            })
            logger.info(f"Agent Output: {response['output']}")
            print(f"Agent: {response['output']}")
            
            chat_history.extend([
                HumanMessage(content=user_input),
                AIMessage(content=response["output"]),
            ])
        except Exception as e:
            logger.error(f"An error occurred: {e}", exc_info=True)
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
