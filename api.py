# -------------------------------
# Weather API Demo using Tomorrow.io
# ---------------------------------
import requests
import openmeteo_requests
import json
from pprint import pprint
import csv
import struct
import openmeteo_requests
import plotly.express as px
import pandas as pd
import requests_cache
from retry_requests import retry

#return my IP>
def get_ip():
 
    url = "https://api.ipify.org/"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.text
        else:
            print(f"Error: HTTP {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None


def generate_ip(count):
    ip_list = []
# Documentation: https://ip-api.com/docs
def get_location(ip: str, format: str):
    """Get location information for an IP address in specified format."""
    try:
        response = requests.get(f"http://ip-api.com/{format}/{ip}", timeout=5)
        if response.status_code == 200:
            data = response.text
            return data
        else:
            print(f"Error: HTTP {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON parsing failed: {e}")
        return None

def get_real_location(lat: float, lon: float):
    """Get real-time weather data for given latitude and longitude."""
    # Construct API URL with location and parameters
   
url = "https://api.open-meteo.com/v1/forecast"
params = {
	"latitude":52.52,
	"longitude": 13.41,
	"hourly": "temperature_2m",
    }


def main():
    print("---------------:----------------")
    ips=get_ip()
    print(f"my IP:{ips}")
       
if __name__ == "__main__":
    main()



# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after = 3600)
retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2)
openmeteo = openmeteo_requests.Client(session = retry_session)

# Make sure all required weather variables are listed here
# The order of variables in hourly or daily is important to assign them correctly below
url = "https://api.open-meteo.com/v1/forecast"

ip= get_ip()
# Get location data in JSON format
loc = get_location(ip, "json")  # format possibilities: json, csv, xml
print("\nLocation setting:")
json_data = json.loads(loc if loc else "{}")
#pprint(json_data)
lat = json_data.get("lat", 52.52)  # Default to Berlin if not found
lon = json_data.get("lon", 13.41)  # Default to Berlin if not found
city = json_data.get("city", "Berlin")
print(f"city:{city},Latitude: {lat}, Longitude: {lon}")
date = input("Enter number of days (1-16): ")
days=int(date)
params = {
	"latitude":lat,
	"longitude":lon,
	"hourly": "temperature_2m",
    "forecast_days":days,
}
responses = openmeteo.weather_api(url, params=params)

# Process first location. Add a for-loop for multiple locations or weather models

response = responses[0]
print(f"Location confirmation")
print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
print(f"Elevation: {response.Elevation()} m asl")
print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

# Process hourly data. The order of variables needs to be the same as requested.
hourly = response.Hourly()
hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy()

hourly_data = {"date": pd.date_range(
	start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
	end = pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
	freq = pd.Timedelta(seconds = hourly.Interval()),
	inclusive = "left"
)}

hourly_data["temperature_2m"] = hourly_temperature_2m

hourly_dataframe = pd.DataFrame(data = hourly_data)
print("\nHourly data\n", hourly_dataframe)



# do not forget to create the folder "temp" if it does not exist
#CSV_TO_WRITE = "temp/temperature.csv"
CSV_TO_WRITE = "homework/HW2/temperature.csv"

with open(CSV_TO_WRITE, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        # Write CSV header
        writer.writerow(
            [ 
                "Date",
                "Temperature_2m",  
            ]
        )
        
        for index in range(len(hourly_dataframe)):
            writer.writerow(
            [
               hourly_dataframe["date"][index],
               hourly_dataframe["temperature_2m"][index],
            ]
            )
            #index = index + 1
              
           
print("end of list")
PATH1 = "homework/HW2/temperature.csv"
#PATH1 = "temp/temperature.csv"  

dataset = pd.read_csv(PATH1)
dataset.rename (
    columns= {
        r"Date": "Date",
        r"Temperature_2m": "Temperature_2m",
                  },
    inplace=True,
)
city_name=city
fig = px.line(
    dataset,
    x="Date",
    y="Temperature_2m",
    #size_max=2,
    #color="yellow",
    title="Temperature in 2m forecast",
    subtitle="city: {city_name} ",
)
fig.show()
print("end of program")