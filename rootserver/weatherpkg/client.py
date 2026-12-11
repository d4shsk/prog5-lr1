import requests

API_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city, api_key, units="metric", lang="ru"):
    params = {
        "q": city,
        "appid": api_key,
        "units": units,
        "lang": lang,
    }
    resp = requests.get(API_URL, params=params, timeout=5)
    resp.raise_for_status()
    return resp.json()


def get_demo_weather(city="Санкт-Петербург"):
    # Тестовые данные, чтобы можно было проверить пакет без API-ключа
    return {
        "name": city,
        "main": {
            "temp": -3.2,
            "feels_like": -7.5,
            "humidity": 84,
        },
        "weather": [
            {"description": "пасмурно, небольшой снег"}
        ],
    }
