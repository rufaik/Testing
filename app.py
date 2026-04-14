import os
from flask import Flask, render_template, request
import requests

app = Flask(__name__)

OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY")
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather_for_city(city: str):
    if not OPENWEATHER_API_KEY:
        raise RuntimeError("OPENWEATHER_API_KEY environment variable is not set.")

    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
    }
    response = requests.get(OPENWEATHER_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if data.get("cod") != 200:
        return None

    weather = data["weather"][0]
    main = data["main"]

    return {
        "city": data.get("name"),
        "country": data.get("sys", {}).get("country"),
        "description": weather.get("description", "").title(),
        "temperature": round(main.get("temp")),
        "feels_like": round(main.get("feels_like")),
        "humidity": main.get("humidity"),
        "icon_url": f"https://openweathermap.org/img/wn/{weather.get('icon')}@2x.png",
    }


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/weather", methods=["POST"])
def weather():
    city = request.form.get("city", "").strip()

    if not city:
        return render_template("index.html", error="Please enter a city name.")

    try:
        weather_data = get_weather_for_city(city)
    except requests.HTTPError:
        return render_template(
            "index.html",
            error="Could not fetch weather data right now. Please try again later.",
        )
    except RuntimeError as exc:
        return render_template("index.html", error=str(exc))
    except requests.RequestException:
        return render_template(
            "index.html",
            error="Network error while fetching weather. Please check your connection.",
        )

    if not weather_data:
        return render_template(
            "index.html",
            error=f"Could not find weather for \u201c{city}\u201d. Please try a different city.",
        )

    return render_template("result.html", weather=weather_data)


if __name__ == "__main__":
    app.run(debug=True)
