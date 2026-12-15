import turtle
import json
import urllib.request
import urllib.parse

W, H = 480, 620

def fetch_weather(city):
    q = urllib.parse.urlencode({"name": city, "count": 1})
    with urllib.request.urlopen(f"https://geocoding-api.open-meteo.com/v1/search?{q}", timeout=10) as r:
        geo = json.load(r)
    if not geo.get("results"):
        raise ValueError("City not found")
    g = geo["results"][0]
    q = urllib.parse.urlencode({
        "latitude": g["latitude"], "longitude": g["longitude"],
        "current": "temperature_2m,wind_speed_10m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,weather_code",
        "temperature_unit": "fahrenheit", "wind_speed_unit": "mph",
        "timezone": "auto", "forecast_days": 4,
    })
    with urllib.request.urlopen(f"https://api.open-meteo.com/v1/forecast?{q}", timeout=10) as r:
        data = json.load(r)
    return g["name"], g.get("country", ""), data

def kind(code):
    if code == 0: return "sun"
    if code in (1, 2): return "partly"
    if code == 3 or code in (45, 48): return "cloud"
    if code in (71, 73, 75, 77, 85, 86): return "snow"
    if code >= 95: return "storm"
    return "rain"

LABEL = {"sun": "Clear", "partly": "Partly cloudy", "cloud": "Cloudy",
         "rain": "Rain", "snow": "Snow", "storm": "Thunderstorm"}

screen = turtle.Screen()
screen.setup(W, H)
screen.title("Turtle Weather")
screen.tracer(0)

pen = turtle.Turtle()
pen.hideturtle()
pen.penup()

def text(x, y, s, size=14, color="white", style="normal", align="center"):
    pen.goto(x, y)
    pen.color(color)
    pen.write(s, align=align, font=("Arial", size, style))

def circle(x, y, r, color):
    pen.goto(x, y - r)
    pen.color(color)
    pen.begin_fill()
    pen.pendown()
    pen.circle(r)
    pen.end_fill()
    pen.penup()

def cloud(x, y, s=1, color="white"):
    for dx, dy, r in [(-18, 0, 14), (0, 8, 18), (20, 0, 14), (0, -2, 14)]:
        circle(x + dx * s, y + dy * s, r * s, color)

def icon(k, x, y, s=1):
    if k == "sun":
        pen.pensize(3 * s)
        pen.color("gold")
        for a in range(0, 360, 45):
            pen.goto(x, y)
            pen.setheading(a)
            pen.forward(22 * s)
            pen.pendown()
            pen.forward(12 * s)
            pen.penup()
        circle(x, y, 18 * s, "gold")
    elif k == "partly":
        circle(x + 12 * s, y + 10 * s, 16 * s, "gold")
        cloud(x - 5 * s, y - 5 * s, s)
    elif k == "cloud":
        cloud(x, y, s, "lightgray")
    elif k in ("rain", "storm"):
        cloud(x, y + 10 * s, s, "slategray")
        pen.pensize(3 * s)
        pen.color("deepskyblue" if k == "rain" else "yellow")
        for dx in (-15, 0, 15):
            pen.goto(x + dx * s, y - 12 * s)
            pen.setheading(260)
            pen.pendown()
            pen.forward(16 * s)
            pen.penup()
    elif k == "snow":
        cloud(x, y + 10 * s, s, "lightgray")
        for dx in (-15, 0, 15):
            circle(x + dx * s, y - 20 * s, 3 * s, "white")

def draw(city="", country="", data=None, error=None):
    pen.clear()
    screen.bgcolor("#1e2a44")
    text(0, 250, "Turtle Weather", 22, "white", "bold")
    text(0, 215, "Click anywhere to search a city", 11, "#9fb0d0")
    if error:
        text(0, 20, error, 16, "salmon")
    elif data:
        cur = data["current"]
        k = kind(cur["weather_code"])
        text(0, 160, f"{city}, {country}", 20, "white", "bold")
        icon(k, 0, 90, 1.6)
        text(0, 10, f"{round(cur['temperature_2m'])}°F", 48, "white", "bold")
        text(0, -25, LABEL[k], 16, "#cfd8ee")
        text(0, -55, f"Wind {round(cur['wind_speed_10m'])} mph", 13, "#9fb0d0")
        d = data["daily"]
        for i in range(1, 4):
            x = -150 + (i - 1) * 150
            pen.goto(x - 60, -110)
            pen.color("#2c3d63")
            pen.begin_fill()
            for _ in range(2):
                pen.pendown(); pen.forward(120); pen.right(90)
                pen.forward(180); pen.right(90)
            pen.end_fill()
            pen.penup()
            text(x, -135, d["time"][i][5:], 13, "white", "bold")
            icon(kind(d["weather_code"][i]), x, -205, 0.8)
            text(x, -285, f"{round(d['temperature_2m_max'][i])}° / {round(d['temperature_2m_min'][i])}°", 13)
    screen.update()

def search(x=None, y=None):
    city = screen.textinput("City", "Enter a city name:")
    if not city:
        return
    try:
        name, country, data = fetch_weather(city)
        draw(name, country, data)
    except Exception as e:
        draw(error=f"Error: {e}")

draw()
screen.onclick(search)
screen.ontimer(search, 300)
screen.mainloop()
