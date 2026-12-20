
import os
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

API_KEY = os.environ.get("OPENWEATHER_API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/weather", methods=["GET"])
def get_weather():
    city = request.args.get("city")

    if not city:
        return jsonify({"error": "City is required"}), 400

    if not API_KEY:
        return jsonify({"error": "Weather API key is not configured"}), 500

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        forecast_response = requests.get(
            FORECAST_URL, params=params, timeout=15
        )
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()

        days = []
        temps = []

        for item in forecast_data.get("list", []):
            if "12:00:00" in item["dt_txt"]:
                days.append(item["dt_txt"].split(" ")[0])
                temps.append(item["main"]["temp"])

        return jsonify({
            "city": data["name"],
            "temperature": round(data["main"]["temp"], 1),
            "condition": data["weather"][0]["description"],
            "humidity": data["main"]["humidity"],
            "wind": data["wind"]["speed"],
            "forecast": {
                "days": days,
                "temps": temps
            }
        })

    except requests.exceptions.RequestException:
        return jsonify({"error": "Unable to fetch weather data"}), 502


if __name__ == "__main__":
    app.run()

