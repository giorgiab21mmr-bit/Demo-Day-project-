

import tkinter as tk
import math
import random

# ==========================================
# BRAINWAVE MONITOR FOR ATHLETES
# Educational EEG Simulation
# ==========================================

SAMPLE_RATE = 128
DURATION = 4
TOTAL_SAMPLES = SAMPLE_RATE * DURATION

# COLOR PALETTE
BG = "#17212B"
PANEL = "#223344"
PANEL_LIGHT = "#2D4053"
WHITE = "#F2F5F7"
MUTED = "#AAB8C5"
CYAN = "#55C6D9"
PURPLE = "#A78BFA"
ORANGE = "#F5B45B"
GREEN = "#65CFA5"
RED = "#EF8585"


# ==========================================
# 1. GENERATE SIMULATED EEG SIGNAL
# ==========================================

def generate_signal(condition):

    signal = []

    for i in range(TOTAL_SAMPLES):

        t = i / SAMPLE_RATE

        theta = 0.8 * math.sin(2 * math.pi * 6 * t)

        if condition == "Eyes Closed":
            alpha_amplitude = 2.5
        else:
            alpha_amplitude = 0.6

        alpha = alpha_amplitude * math.sin(
            2 * math.pi * 10 * t
        )

        beta = 0.5 * math.sin(
            2 * math.pi * 20 * t
        )

        noise = random.uniform(-0.4, 0.4)

        signal.append(theta + alpha + beta + noise)

    return signal


# ==========================================
# 2. CALCULATE FREQUENCY SPECTRUM
# ==========================================

def calculate_spectrum(signal):

    spectrum = []
    n = len(signal)

    for k in range(n // 2):

        real = 0
        imaginary = 0

        for i in range(n):

            angle = 2 * math.pi * k * i / n

            real += signal[i] * math.cos(angle)
            imaginary -= signal[i] * math.sin(angle)

        power = real ** 2 + imaginary ** 2

        frequency = k * SAMPLE_RATE / n

        spectrum.append((frequency, power))

    return spectrum


# ==========================================
# 3. ANALYZE FREQUENCY BANDS
# ==========================================

def analyze_bands(spectrum):

    bands = {
        "Theta": 0,
        "Alpha": 0,
        "Beta": 0
    }

    for frequency, power in spectrum:

        if 4 <= frequency < 8:
            bands["Theta"] += power

        elif 8 <= frequency < 13:
            bands["Alpha"] += power

        elif 13 <= frequency < 30:
            bands["Beta"] += power

    total = sum(bands.values())

    if total == 0:
        percentages = {
            "Theta": 0,
            "Alpha": 0,
            "Beta": 0
        }
    else:
        percentages = {
            name: value / total * 100
            for name, value in bands.items()
        }

    return bands, percentages


# ==========================================
# 4. SIMPLE CLASSIFICATION
# ==========================================

def classify_condition(percentages):

    if percentages["Alpha"] > 45:
        return "Eyes Closed"

    return "Eyes Open"


# ==========================================
# 5. DRAW WAVEFORM
# ==========================================

def draw_waveform(signal):

    waveform_canvas.delete("all")

    width = 620
    height = 100
    middle = height / 2

    waveform_canvas.create_line(
        0, middle, width, middle,
        fill=PANEL_LIGHT
    )

    points = []

    for i, value in enumerate(signal):

        x = i * width / len(signal)
        y = middle - value * 12

        points.extend([x, y])

    waveform_canvas.create_line(
        points,
        fill=CYAN,
        width=2
    )


# ==========================================
# 6. DRAW FREQUENCY SPECTRUM
# ==========================================

def draw_spectrum(spectrum):

    spectrum_canvas.delete("all")

    width = 620
    height = 100
    bottom = height - 12

    spectrum_canvas.create_line(
        0, bottom, width, bottom,
        fill=PANEL_LIGHT
    )

    max_power = max(
        [power for frequency, power in spectrum
         if frequency <= 30] + [1]
    )

    for frequency, power in spectrum:

        if frequency > 30:
            continue

        x = frequency / 30 * width

        bar_height = (power / max_power) * 70

        if 4 <= frequency < 8:
            color = PURPLE
        elif 8 <= frequency < 13:
            color = CYAN
        elif 13 <= frequency < 30:
            color = ORANGE
        else:
            color = MUTED

        spectrum_canvas.create_line(
            x, bottom,
            x, bottom - bar_height,
            fill=color,
            width=2
        )


# ==========================================
# 7. DRAW BRAINWAVE BARS
# ==========================================

def draw_bars(percentages):

    bars_canvas.delete("all")

    names = ["Theta", "Alpha", "Beta"]
    colors = [PURPLE, CYAN, ORANGE]

    for i, name in enumerate(names):

        y = 22 + i * 27
        value = percentages[name]

        bars_canvas.create_text(
            55, y,
            text=name,
            fill=WHITE,
            font=("Arial", 9, "bold")
        )

        bars_canvas.create_rectangle(
            110, y - 7,
            500, y + 7,
            fill=PANEL_LIGHT,
            outline=""
        )

        bars_canvas.create_rectangle(
            110, y - 7,
            110 + value * 3.9, y + 7,
            fill=colors[i],
            outline=""
        )

        bars_canvas.create_text(
            550, y,
            text=f"{value:.1f}%",
            fill=WHITE,
            font=("Arial", 9)
        )


# ==========================================
# 8. RUN ANALYSIS
# ==========================================

def run_analysis(condition):

    signal = generate_signal(condition)

    spectrum = calculate_spectrum(signal)

    _, percentages = analyze_bands(spectrum)

    prediction = classify_condition(percentages)

    draw_waveform(signal)
    draw_spectrum(spectrum)
    draw_bars(percentages)

    condition_label.config(
        text=f"CURRENT CONDITION: {condition}"
    )

    result_label.config(
        text=(
            f"THETA  {percentages['Theta']:.1f}%     "
            f"ALPHA  {percentages['Alpha']:.1f}%     "
            f"BETA  {percentages['Beta']:.1f}%"
        )
    )

    prediction_label.config(
        text=f"SIMULATED CLASSIFICATION: {prediction}"
    )


# ==========================================
# 9. COMPARISON WINDOW
# ==========================================

def compare_conditions():

    open_signal = generate_signal("Eyes Open")
    closed_signal = generate_signal("Eyes Closed")

    open_spectrum = calculate_spectrum(open_signal)
    closed_spectrum = calculate_spectrum(closed_signal)

    _, open_results = analyze_bands(open_spectrum)
    _, closed_results = analyze_bands(closed_spectrum)

    popup = tk.Toplevel(window)

    popup.title("Brainwave Comparison")
    popup.geometry("480x390")
    popup.configure(bg=BG)
    popup.resizable(False, False)

    tk.Label(
        popup,
        text="BRAINWAVE COMPARISON",
        bg=BG,
        fg=CYAN,
        font=("Arial", 15, "bold")
    ).pack(pady=(15, 5))

    tk.Label(
        popup,
        text="SIMULATED EEG DATA",
        bg=BG,
        fg=MUTED,
        font=("Arial", 8)
    ).pack(pady=(0, 15))

    table = tk.Frame(popup, bg=PANEL)
    table.pack(padx=18, fill="x")

    headers = [
        ("BAND", 0),
        ("EYES OPEN", 1),
        ("EYES CLOSED", 2),
        ("DIFFERENCE", 3)
    ]

    for title, column in headers:

        tk.Label(
            table,
            text=title,
            bg=PANEL,
            fg=MUTED,
            font=("Arial", 8, "bold"),
            width=12
        ).grid(row=0, column=column, padx=2, pady=12)

    colors = {
        "Theta": PURPLE,
        "Alpha": CYAN,
        "Beta": ORANGE
    }

    for row, name in enumerate(
        ["Theta", "Alpha", "Beta"], start=1
    ):

        open_value = open_results[name]
        closed_value = closed_results[name]

        difference = closed_value - open_value

        tk.Label(
            table,
            text=name,
            bg=PANEL,
            fg=colors[name],
            font=("Arial", 9, "bold"),
            width=12
        ).grid(row=row, column=0, padx=2, pady=12)

        tk.Label(
            table,
            text=f"{open_value:.1f}%",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 9),
            width=12
        ).grid(row=row, column=1, padx=2)

        tk.Label(
            table,
            text=f"{closed_value:.1f}%",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 9),
            width=12
        ).grid(row=row, column=2, padx=2)

        tk.Label(
            table,
            text=f"{difference:+.1f}",
            bg=PANEL,
            fg=GREEN if difference >= 0 else RED,
            font=("Arial", 9, "bold"),
            width=12
        ).grid(row=row, column=3, padx=2)

    alpha_difference = (
        closed_results["Alpha"] - open_results["Alpha"]
    )

    tk.Label(
        popup,
        text="MAIN OBSERVATION",
        bg=BG,
        fg=CYAN,
        font=("Arial", 10, "bold")
    ).pack(pady=(18, 5))

    observation = (
        f"Alpha changes by {alpha_difference:+.1f} "
        "percentage points between conditions.\n\n"
        "In this simulation, Alpha is designed to be\n"
        "stronger with eyes closed."
    )

    tk.Label(
        popup,
        text=observation,
        bg=BG,
        fg=WHITE,
        font=("Arial", 9),
        justify="center"
    ).pack(pady=5)

    tk.Button(
        popup,
        text="CLOSE",
        command=popup.destroy,
        bg=CYAN,
        fg=BG,
        font=("Arial", 9, "bold"),
        width=12,
        relief="flat"
    ).pack(pady=12)


# ==========================================
# 10. MAIN INTERFACE
# ==========================================

window = tk.Tk()

window.title("Brainwave Monitor for Athletes")
window.geometry("700x780")
window.minsize(650, 700)
window.configure(bg=BG)
window.resizable(False, False)


# TITLE

tk.Label(
    window,
    text="BRAINWAVE MONITOR",
    bg=BG,
    fg=CYAN,
    font=("Arial", 16, "bold")
).pack(pady=(12, 2))

tk.Label(
    window,
    text="FOR ATHLETES  |  EEG FREQUENCY ANALYSIS",
    bg=BG,
    fg=MUTED,
    font=("Arial", 8)
).pack(pady=(0, 10))


# BUTTONS

button_frame = tk.Frame(window, bg=BG)
button_frame.pack(pady=8)

tk.Button(
    button_frame,
    text="EYES OPEN",
    command=lambda: run_analysis("Eyes Open"),
    bg=CYAN,
    fg=BG,
    font=("Arial", 9, "bold"),
    width=13,
    relief="flat"
).pack(side="left", padx=5)

tk.Button(
    button_frame,
    text="EYES CLOSED",
    command=lambda: run_analysis("Eyes Closed"),
    bg=GREEN,
    fg=BG,
    font=("Arial", 9, "bold"),
    width=13,
    relief="flat"
).pack(side="left", padx=5)

tk.Button(
    button_frame,
    text="COMPARE",
    command=compare_conditions,
    bg=ORANGE,
    fg=BG,
    font=("Arial", 9, "bold"),
    width=13,
    relief="flat"
).pack(side="left", padx=5)


# CURRENT CONDITION

condition_label = tk.Label(
    window,
    text="SELECT A CONDITION TO START",
    bg=BG,
    fg=WHITE,
    font=("Arial", 10, "bold")
)
condition_label.pack(pady=7)


# WAVEFORM PANEL

tk.Label(
    window,
    text="EEG SIGNAL",
    bg=BG,
    fg=CYAN,
    font=("Arial", 10, "bold")
).pack(pady=(7, 3))

waveform_canvas = tk.Canvas(
    window,
    width=620,
    height=100,
    bg=PANEL,
    highlightthickness=0
)
waveform_canvas.pack()


# SPECTRUM PANEL

tk.Label(
    window,
    text="FREQUENCY SPECTRUM",
    bg=BG,
    fg=CYAN,
    font=("Arial", 10, "bold")
).pack(pady=(10, 3))

spectrum_canvas = tk.Canvas(
    window,
    width=620,
    height=100,
    bg=PANEL,
    highlightthickness=0
)
spectrum_canvas.pack()


# DISTRIBUTION PANEL

tk.Label(
    window,
    text="BRAINWAVE DISTRIBUTION",
    bg=BG,
    fg=CYAN,
    font=("Arial", 10, "bold")
).pack(pady=(10, 3))

bars_canvas = tk.Canvas(
    window,
    width=620,
    height=100,
    bg=PANEL,
    highlightthickness=0
)
bars_canvas.pack()


# RESULTS

result_label = tk.Label(
    window,
    text="THETA  --     ALPHA  --     BETA  --",
    bg=PANEL,
    fg=WHITE,
    font=("Arial", 9, "bold"),
    padx=10,
    pady=10
)
result_label.pack(pady=10)

prediction_label = tk.Label(
    window,
    text="SIMULATED CLASSIFICATION: --",
    bg=BG,
    fg=ORANGE,
    font=("Arial", 9, "bold")
)
prediction_label.pack(pady=5)


# FOOTER

tk.Label(
    window,
    text="Educational simulation - Not real EEG measurements",
    bg=BG,
    fg=MUTED,
    font=("Arial", 8)
).pack(pady=12)


# START

window.mainloop()
