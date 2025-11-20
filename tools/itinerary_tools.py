import os
import requests
from typing import Type, Optional
from langchain.tools import BaseTool
from langchain_core.pydantic_v1 import BaseModel, Field

class PlanRouteInput(BaseModel):
    origin: str = Field(description="The start location (longitude,latitude), e.g., '116.481028,39.989643'. Or a place name if you can resolve it first (currently requires coordinates).")
    destination: str = Field(description="The destination location (longitude,latitude).")
    mode: str = Field(description="The travel mode: 'walking', 'transit', 'driving', 'bicycling'.")
    city: Optional[str] = Field(default=None, description="City name, required for transit mode.")

class SearchPOIInput(BaseModel):
    location: str = Field(description="The center location (longitude,latitude) to search around.")
    keywords: str = Field(description="Keywords for the search, e.g., 'hotel', 'restaurant'.")
    radius: int = Field(default=1000, description="Search radius in meters.")

class PlanRouteTool(BaseTool):
    name = "plan_route"
    description = "Plans a route between two points using Amap (Gaode) API."
    args_schema: Type[BaseModel] = PlanRouteInput

    def _run(self, origin: str, destination: str, mode: str, city: str = None):
        api_key = os.getenv("AMAP_API_KEY")
        if not api_key:
            return "Error: Amap API key not found."

        base_url = "https://restapi.amap.com/v3/direction"
        
        # Map mode to API endpoint/parameters
        if mode == 'walking':
            url = f"{base_url}/walking?origin={origin}&destination={destination}&key={api_key}"
        elif mode == 'transit':
            if not city:
                return "Error: City is required for transit route planning."
            url = f"{base_url}/transit/integrated?origin={origin}&destination={destination}&city={city}&key={api_key}"
        elif mode == 'driving':
            url = f"{base_url}/driving?origin={origin}&destination={destination}&key={api_key}"
        elif mode == 'bicycling':
            url = f"{base_url}/bicycling?origin={origin}&destination={destination}&key={api_key}"
        else:
            return f"Error: Unsupported travel mode '{mode}'."

        try:
            response = requests.get(url)
            data = response.json()

            if data['status'] == '1':
                route = data['route']
                paths = route.get('paths', [])
                if not paths and mode == 'transit':
                     paths = route.get('transits', [])

                if paths:
                    # Extract basic info from the first path
                    path = paths[0]
                    distance = path.get('distance', 'Unknown')
                    duration = path.get('duration', 'Unknown')
                    return f"Route found via {mode}. Distance: {distance} meters. Estimated duration: {duration} seconds."
                else:
                    return "No route found."
            else:
                return f"Error from Amap API: {data.get('info', 'Unknown error')}"
        except Exception as e:
            return f"Error planning route: {e}"

class SearchPOITool(BaseTool):
    name = "search_nearby_pois"
    description = "Searches for nearby POIs (e.g., hotels, restaurants) using Amap API."
    args_schema: Type[BaseModel] = SearchPOIInput

    def _run(self, location: str, keywords: str, radius: int = 1000):
        api_key = os.getenv("AMAP_API_KEY")
        if not api_key:
            return "Error: Amap API key not found."

        url = f"https://restapi.amap.com/v3/place/around?key={api_key}&location={location}&keywords={keywords}&radius={radius}"

        try:
            response = requests.get(url)
            data = response.json()

            if data['status'] == '1':
                pois = data.get('pois', [])
                if not pois:
                    return "No POIs found."
                
                poi_list = []
                for poi in pois[:5]: # Limit to top 5
                    name = poi.get('name')
                    address = poi.get('address')
                    poi_type = poi.get('type')
                    distance = poi.get('distance')
                    rating = poi.get('biz_ext', {}).get('rating', 'N/A')
                    poi_list.append(f"Name: {name}, Address: {address}, Type: {poi_type}, Distance: {distance}m, Rating: {rating}")
                
                return "\n".join(poi_list)
            else:
                return f"Error from Amap API: {data.get('info', 'Unknown error')}"
        except Exception as e:
            return f"Error searching POIs: {e}"

class GeocodeInput(BaseModel):
    address: str = Field(description="The address or place name to convert to coordinates, e.g., 'Beijing West Station'.")
    city: Optional[str] = Field(default=None, description="Optional city name to narrow down the search.")

class GeocodeTool(BaseTool):
    name = "geocode_address"
    description = "Converts an address or place name to coordinates (longitude,latitude) using Amap API."
    args_schema: Type[BaseModel] = GeocodeInput

    def _run(self, address: str, city: str = None):
        api_key = os.getenv("AMAP_API_KEY")
        if not api_key:
            return "Error: Amap API key not found."

        url = f"https://restapi.amap.com/v3/geocode/geo?address={address}&key={api_key}"
        if city:
            url += f"&city={city}"

        try:
            response = requests.get(url)
            data = response.json()

            if data['status'] == '1' and data['count'] != '0':
                geocodes = data.get('geocodes', [])
                if geocodes:
                    location = geocodes[0].get('location')
                    formatted_address = geocodes[0].get('formatted_address')
                    return f"Coordinates for '{address}': {location}. Formatted Address: {formatted_address}"
                else:
                    return "No coordinates found."
            else:
                return f"Error from Amap API: {data.get('info', 'Unknown error or no result')}"
        except Exception as e:
            return f"Error geocoding address: {e}"

# Export tools list
itinerary_tools = [PlanRouteTool(), SearchPOITool(), GeocodeTool()]
