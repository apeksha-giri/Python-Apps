"""Weather app drawn with Python turtle.

Weather data: Open-Meteo (https://open-meteo.com) - free, no API key needed.
Press SPACE to search for another city, or ESC to quit.
"""

import json
import turtle
import urllib.parse
import urllib.request

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


# ---------- 1. Get the data ----------

def get_json(url, params):
    """Call a web address and return its JSON reply as a dictionary."""
    full_url = url + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(full_url, timeout=10) as response:
        return json.load(response)


def get_weather(city):
    """Return a dictionary of current weather for a city name."""
    places = get_json(GEO_URL, {"name": city, "count": 1}).get("results")
    if not places:
        raise ValueError(f"City not found: {city}")
    place = places[0]

    data = get_json(WEATHER_URL, {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,apparent_temperature,"
                   "relative_humidity_2m,wind_speed_10m,weather_code,is_day",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "auto",
    })
    current = data["current"]
    return {
        "place": f"{place['name']}, {place.get('country', '')}".strip(", "),
        "temp": round(current["temperature_2m"]),
        "feels": round(current["apparent_temperature"]),
        "humidity": current["relative_humidity_2m"],
        "wind": round(current["wind_speed_10m"]),
        "code": current["weather_code"],
        "is_day": current["is_day"] == 1,
    }


def describe(code):
    """Turn a weather code number into (description, icon name)."""
    if code == 0:
        return "Clear sky", "clear"
    if code in (1, 2):
        return "Partly cloudy", "partly"
    if code == 3:
        return "Overcast", "cloud"
    if code in (45, 48):
        return "Fog", "fog"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snow", "snow"
    if code in (95, 96, 99):
        return "Thunderstorm", "storm"
    return "Rain", "rain"


# ---------- 2. Drawing helpers ----------

def circle(x, y, radius, color):
    """Draw a filled circle centred on (x, y)."""
    pen.penup()
    pen.goto(x, y - radius)
    pen.setheading(0)
    pen.color(color)
    pen.begin_fill()
    pen.circle(radius)
    pen.end_fill()


def line(x1, y1, x2, y2, color, width):
    pen.penup()
    pen.goto(x1, y1)
    pen.color(color)
    pen.pensize(width)
    pen.pendown()
    pen.goto(x2, y2)
    pen.penup()


def text(x, y, message, size, style="normal"):
    pen.penup()
    pen.goto(x, y)
    pen.color("white")
    pen.write(message, align="center", font=("Arial", size, style))


def draw_sun(x, y):
    for angle in range(0, 360, 30):
        pen.penup()
        pen.goto(x, y)
        pen.setheading(angle)
        pen.forward(62)
        pen.color("#FFD54A")
        pen.pensize(5)
        pen.pendown()
        pen.forward(20)
    circle(x, y, 50, "#FFD54A")


def draw_moon(x, y, sky):
    circle(x, y, 50, "#F4F1D0")
    circle(x + 22, y + 14, 42, sky)      # covers part of it: a crescent


def draw_cloud(x, y, color="white"):
    for dx, dy, radius in ((-50, 0, 30), (-15, 18, 40), (30, 10, 35), (60, -4, 26)):
        circle(x + dx, y + dy, radius, color)
    line(x - 50, y - 15, x + 60, y - 15, color, 30)


def draw_icon(icon, is_day, sky):
    if icon == "clear":
        if is_day:
            draw_sun(0, 120)
        else:
            draw_moon(0, 120, sky)
    elif icon == "partly":
        if is_day:
            draw_sun(40, 150)
        else:
            draw_moon(40, 150, sky)
        draw_cloud(-15, 105)
    elif icon == "fog":
        for y in (160, 135, 110, 85):
            line(-80, y, 80, y, "#E3E8EC", 10)
    else:
        draw_cloud(0, 140, "white" if icon == "cloud" else "#DCE3EA")

    if icon == "rain":
        for x in (-45, -15, 15, 45):
            line(x, 95, x - 10, 70, "#8FD3FF", 5)
    elif icon == "snow":
        for x, y in ((-45, 90), (-15, 72), (15, 90), (45, 72)):
            circle(x, y, 6, "white")
    elif icon == "storm":
        line(10, 105, -10, 80, "#FFD54A", 7)
        line(-10, 80, 12, 80, "#FFD54A", 7)
        line(12, 80, -8, 52, "#FFD54A", 7)


# ---------- 3. Screens ----------

def show_message(message):
    pen.clear()
    screen.bgcolor("#34495E")
    text(0, 0, message, 16)
    text(0, -260, "SPACE: search a city     ESC: quit", 12)
    screen.update()


def show_weather(weather):
    description, icon = describe(weather["code"])
    if not weather["is_day"]:
        sky = "#1B2A49"
    elif icon in ("clear", "partly"):
        sky = "#3D8FD1"
    else:
        sky = "#5F7587"

    pen.clear()
    screen.bgcolor(sky)
    text(0, 230, weather["place"], 24, "bold")
    draw_icon(icon, weather["is_day"], sky)
    text(0, -70, f"{weather['temp']}°F", 54, "bold")
    text(0, -110, description, 20)

    details = (
        (-150, "Feels like", f"{weather['feels']}°F"),
        (0, "Humidity", f"{weather['humidity']}%"),
        (150, "Wind", f"{weather['wind']} mph"),
    )
    for x, label, value in details:
        text(x, -180, label, 12)
        text(x, -210, value, 18, "bold")

    text(0, -260, "SPACE: search a city     ESC: quit", 12)
    screen.update()


def search():
    """Ask for a city, then show its weather or a clear error."""
    city = screen.textinput("Weather", "Enter a city name:")
    screen.listen()                       # the popup steals the keyboard
    if not city or not city.strip():
        return

    show_message("Loading...")
    try:
        show_weather(get_weather(city.strip()))
    except ValueError as error:
        show_message(str(error))
    except OSError as error:              # no internet, timeout, SSL problem
        print("Connection error:", error)
        show_message("Could not reach the weather service.")


# ---------- 4. Start the app ----------

if __name__ == "__main__":
    screen = turtle.Screen()
    screen.setup(520, 620)
    screen.title("Turtle Weather")
    screen.tracer(0)                      # draw instantly, no animation

    pen = turtle.Turtle()
    pen.hideturtle()

    screen.onkey(search, "space")
    screen.onkey(screen.bye, "Escape")
    screen.listen()

    show_message("Welcome! Press SPACE to begin.")
    search()
    screen.mainloop()
