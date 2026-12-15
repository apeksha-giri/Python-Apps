import turtle

# ---------- Screen ----------
screen = turtle.Screen()
screen.title("Turtle Calculator")
screen.setup(340, 520)
screen.bgcolor("#1e1e1e")
screen.tracer(0)

pen = turtle.Turtle()
pen.hideturtle()
pen.penup()
pen.speed(0)

BTN_W, BTN_H, GAP = 70, 60, 10
LEFT, TOP = -145, 120

LAYOUT = [
    ["C", "<", "/", "*"],
    ["7", "8", "9", "-"],
    ["4", "5", "6", "+"],
    ["1", "2", "3", "="],
    ["0", ".", "(", ")"],
]

buttons = []  # (x1, y1, x2, y2, label)
expr = ""
result_shown = False


def color_for(label):
    if label == "=":
        return "#e67e22"
    if label in "/*-+":
        return "#555555"
    if label in ("C", "<"):
        return "#c0392b"
    return "#3a3a3a"


def draw_rect(x, y, w, h, fill):
    pen.goto(x, y)
    pen.color("#111111", fill)
    pen.begin_fill()
    for d in (w, h, w, h):
        pen.forward(d)
        pen.left(90)
    pen.end_fill()


def draw_display():
    draw_rect(-155, 160, 310, -70 + 0, "#2d2d2d") if False else None
    pen.goto(-155, 150)
    pen.setheading(0)
    pen.color("#111111", "#c8e6c9")
    pen.begin_fill()
    for d in (310, 70, 310, 70):
        pen.forward(d)
        pen.left(90)
    pen.end_fill()
    text = expr if expr else "0"
    if len(text) > 18:
        text = "…" + text[-17:]
    pen.goto(145, 168)
    pen.color("black")
    pen.write(text, align="right", font=("Courier", 20, "bold"))


def draw_buttons():
    for (x1, y1, x2, y2, label) in buttons:
        pen.setheading(0)
        draw_rect(x1, y1, BTN_W, BTN_H, color_for(label))
        pen.goto((x1 + x2) / 2, y1 + 15)
        pen.color("white")
        pen.write(label, align="center", font=("Arial", 20, "bold"))


def redraw():
    pen.clear()
    pen.setheading(0)
    draw_display()
    draw_buttons()
    screen.update()


def build():
    for r, row in enumerate(LAYOUT):
        for c, label in enumerate(row):
            x1 = LEFT + c * (BTN_W + GAP)
            y2 = TOP - r * (BTN_H + GAP)
            y1 = y2 - BTN_H
            buttons.append((x1, y1, x1 + BTN_W, y2, label))


def press(label):
    global expr, result_shown
    if label == "C":
        expr = ""
    elif label == "<":
        expr = expr[:-1]
    elif label == "=":
        try:
            # only allow safe characters
            if expr and all(ch in "0123456789.+-*/() " for ch in expr):
                val = eval(expr, {"__builtins__": {}}, {})
                expr = str(round(val, 10)).rstrip("0").rstrip(".") if isinstance(val, float) else str(val)
        except ZeroDivisionError:
            expr = "Div by 0"
        except Exception:
            expr = "Error"
        result_shown = True
        redraw()
        return
    else:
        if expr in ("Error", "Div by 0"):
            expr = ""
        if result_shown and label in "0123456789.(":
            expr = ""
        expr += label
    result_shown = False
    redraw()


def on_click(x, y):
    for (x1, y1, x2, y2, label) in buttons:
        if x1 <= x <= x2 and y1 <= y <= y2:
            press(label)
            return


def key(label):
    return lambda: press(label)


build()
screen.onclick(on_click)
for ch in "0123456789.+-*/()":
    screen.onkey(key(ch), ch)
screen.onkey(key("="), "Return")
screen.onkey(key("<"), "BackSpace")
screen.onkey(key("C"), "Escape")
screen.listen()
redraw()
screen.mainloop()
