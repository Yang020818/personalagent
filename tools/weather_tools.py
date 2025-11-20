import os
import requests
from typing import Type, Optional
from langchain.tools import BaseTool
from langchain_core.pydantic_v1 import BaseModel, Field

class GetWeatherInput(BaseModel):
    location: Optional[str] = Field(default=None, description="The city and country code, e.g., 'London, UK'. If not provided, infers from IP.")
    date: Optional[str] = Field(default=None, description="The date for the forecast in YYYY-MM-DD format. If not provided, returns current weather.")

class GetWeatherTool(BaseTool):
    name = "get_weather"
    description = "Gets the current weather or forecast. If location is not specified, it defaults to the user's current location based on IP."
    args_schema: Type[BaseModel] = GetWeatherInput

    def _run(self, location: str = None, date: str = None):
        api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        if not api_key:
            return "Error: OpenWeatherMap API key not found."

        try:
            # If location is not provided, get it from IP
            if not location:
                try:
                    ip_response = requests.get('https://ipapi.co/json/')
                    if ip_response.status_code == 200:
                        ip_data = ip_response.json()
                        location = f"{ip_data.get('city')},{ip_data.get('country_code')}"
                    else:
                        return "Error: Could not determine current location from IP. Please specify a location."
                except Exception as e:
                    return f"Error fetching location from IP: {e}"

            if not date:
                # Current weather
                url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
                response = requests.get(url)
                data = response.json()
                
                if response.status_code == 200:
                    weather_desc = data['weather'][0]['description']
                    temp = data['main']['temp']
                    return f"Current weather in {location}: {weather_desc}, Temperature: {temp}°C"
                else:
                    return f"Error fetching weather: {data.get('message', 'Unknown error')}"
            else:
                # Forecast (simplified for 5 day / 3 hour)
                url = f"http://api.openweathermap.org/data/2.5/forecast?q={location}&appid={api_key}&units=metric"
                response = requests.get(url)
                data = response.json()

                if response.status_code == 200:
                    # Simple logic to find the forecast for the specific date (noon)
                    forecasts = data.get('list', [])
                    target_forecast = None
                    for item in forecasts:
                        if date in item['dt_txt'] and "12:00:00" in item['dt_txt']:
                            target_forecast = item
                            break
                    
                    if target_forecast:
                        weather_desc = target_forecast['weather'][0]['description']
                        temp = target_forecast['main']['temp']
                        return f"Forecast for {location} on {date}: {weather_desc}, Temperature: {temp}°C"
                    else:
                        return f"No forecast found for {date} (Note: Free API only supports 5-day forecast)."
                else:
                    return f"Error fetching forecast: {data.get('message', 'Unknown error')}"

        except Exception as e:
            return f"Error: {e}"

# Export tools list
weather_tools = [GetWeatherTool()]
