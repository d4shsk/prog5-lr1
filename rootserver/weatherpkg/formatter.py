def kelvin_to_celsius(temp_k):
    return round(temp_k - 273.15, 1)


def format_weather(data):
    city = data.get("name", "Неизвестный город")
    main = data.get("main", {})
    weather_list = data.get("weather", [{}])

    temp = main.get("temp")
    feels_like = main.get("feels_like")
    humidity = main.get("humidity")
    desc = weather_list[0].get("description", "нет данных")

    return (
        f"Город: {city}\n"
        f"Температура: {temp} C (ощущается как {feels_like} C)\n"
        f"Влажность: {humidity}%\n"
        f"Описание: {desc}"
    )
