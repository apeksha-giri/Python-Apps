import math
import secrets
import string
import turtle

MAX_LEN, MIN_LEN = 64, 4
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?/~"
RNG = secrets.SystemRandom()

options = {"Lowercase": True, "Uppercase": True, "Digits": True, "Symbols": True}
POOLS = {
    "Lowercase": string.ascii_lowercase,
    "Uppercase": string.ascii_uppercase,
    "Digits": string.digits,
    "Symbols": SYMBOLS,
}


def generate(length, opts):
    """Cryptographically secure password with at least one char per chosen class."""
    length = max(MIN_LEN, min(MAX_LEN, length))
    pools = [POOLS[k] for k, on in opts.items() if on]
    if not pools:
        return ""
    chars = [secrets.choice(p) for p in pools]
    allchars = "".join(pools)
    chars += [secrets.choice(allchars) for _ in range(length - len(chars))]
    RNG.shuffle(chars)
    return "".join(chars)


def entropy_bits(length, opts):
    size = sum(len(POOLS[k]) for k, on in opts.items() if on)
    return length * math.log2(size) if size else 0


def strength(bits):
    if bits < 40:
        return "Weak", "#e74c3c", 0.25
    if bits < 60:
        return "Fair", "#e67e22", 0.5
    if bits < 90:
        return "Strong", "#f1c40f", 0.75
    return "Very strong", "#2ecc71", 1.0


# ---------- UI ----------
if __name__ == "__main__":
    screen = turtle.Screen()
    screen.setup(480, 560)
    screen.title("Turtle Password Generator")
    screen.bgcolor("#1e1e1e")
    screen.tracer(0)

    pen = turtle.Turtle(visible=False)
    pen.penup()
    pen.speed(0)

    state = {"length": 16, "password": "", "msg": "Click Generate"}
    buttons = []  # (x1, y1, x2, y2, action)

    def rect(x1, y1, x2, y2, fill):
        pen.goto(x1, y1)
        pen.setheading(0)
        pen.color("#111111", fill)
        pen.begin_fill()
        for d in (x2 - x1, y2 - y1, x2 - x1, y2 - y1):
            pen.forward(d)
            pen.left(90)
        pen.end_fill()

    def button(x1, y1, x2, y2, label, fill, action, size=13):
        rect(x1, y1, x2, y2, fill)
        pen.goto((x1 + x2) / 2, (y1 + y2) / 2 - size * 0.75)
        pen.color("white")
        pen.write(label, align="center", font=("Arial", size, "bold"))
        buttons.append((x1, y1, x2, y2, action))

    def text(x, y, s, size=13, color="white", align="left", font="Arial"):
        pen.goto(x, y)
        pen.color(color)
        pen.write(s, align=align, font=(font, size, "bold"))

    def draw():
        pen.clear()
        buttons.clear()
        text(0, 230, "Password Generator", 22, align="center")

        # password display (wraps at 32 chars)
        rect(-210, 120, 210, 210, "#c8e6c9")
        pw = state["password"] or "(none)"
        for i in range(0, len(pw), 32):
            text(0, 175 - (i // 32) * 30, pw[i:i + 32], 16, "black", "center", "Courier")

        # length controls
        text(-210, 82, f"Length: {state['length']}  (max {MAX_LEN})", 14)
        button(60, 75, 100, 110, "-", "#555555", "dec", 16)
        button(105, 75, 145, 110, "+", "#555555", "inc", 16)
        button(150, 75, 210, 110, "Max", "#555555", "max", 12)

        # option toggles
        for i, name in enumerate(options):
            col, row = i % 2, i // 2
            x1 = -210 + col * 215
            y2 = 55 - row * 50
            on = options[name]
            button(x1, y2 - 40, x1 + 205, y2, ("[x] " if on else "[ ] ") + name,
                   "#2e7d32" if on else "#3a3a3a", "opt:" + name)

        # strength meter
        bits = entropy_bits(state["length"], options)
        label, color, frac = strength(bits)
        if not state["password"]:
            label, color, frac = "-", "#555555", 0
        rect(-210, -85, 210, -65, "#333333")
        if frac:
            rect(-210, -85, -210 + 420 * frac, -65, color)
        text(-210, -110, f"Strength: {label}   (~{bits:.0f} bits)", 12, "#dddddd")

        button(-210, -180, -5, -130, "Generate", "#e67e22", "gen", 16)
        button(5, -180, 210, -130, "Copy", "#2980b9", "copy", 16)
        text(0, -220, state["msg"], 12, "#bbbbbb", "center")
        screen.update()

    def do_generate():
        if not any(options.values()):
            state["password"] = ""
            state["msg"] = "Select at least one character type"
        else:
            state["password"] = generate(state["length"], options)
            state["msg"] = "Generated"
        draw()

    def do_copy():
        if not state["password"]:
            state["msg"] = "Nothing to copy"
        else:
            try:
                root = screen.getcanvas().winfo_toplevel()
                root.clipboard_clear()
                root.clipboard_append(state["password"])
                root.update()
                state["msg"] = "Copied to clipboard"
            except Exception as e:
                state["msg"] = f"Copy failed: {e}"
        draw()

    def set_len(n):
        state["length"] = max(MIN_LEN, min(MAX_LEN, n))
        if state["password"]:
            do_generate()
        else:
            draw()

    def on_click(x, y):
        for x1, y1, x2, y2, action in buttons:
            if x1 <= x <= x2 and y1 <= y <= y2:
                if action == "gen":
                    do_generate()
                elif action == "copy":
                    do_copy()
                elif action == "inc":
                    set_len(state["length"] + 1)
                elif action == "dec":
                    set_len(state["length"] - 1)
                elif action == "max":
                    set_len(MAX_LEN)
                elif action.startswith("opt:"):
                    name = action[4:]
                    options[name] = not options[name]
                    do_generate() if state["password"] else draw()
                return

    screen.onclick(on_click)
    screen.onkey(do_generate, "Return")
    screen.onkey(lambda: set_len(state["length"] + 1), "Up")
    screen.onkey(lambda: set_len(state["length"] - 1), "Down")
    screen.listen()
    do_generate()
    screen.mainloop()
