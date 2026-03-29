import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import pandas as pd
import threading
import time

# ── Load model and columns ──────────────────────────────────────────────────
model   = joblib.load("insurance_model.pkl")
columns = joblib.load("model_columns.pkl")

# ── Color scheme ────────────────────────────────────────────────────────────
COLORS = {
    'bg'           : '#f5f7fa',
    'card'         : '#ffffff',
    'primary'      : '#2563eb',
    'primary_hover': '#1d4ed8',
    'text'         : '#1e293b',
    'text_light'   : '#64748b',
    'success'      : '#10b981',
    'border'       : '#e2e8f0'
}

# ── Prediction logic ─────────────────────────────────────────────────────────
def predict_premium():
    try:
        predict_btn.config(text="Calculating...", state="disabled")
        root.update()
        time.sleep(0.8)

        age      = int(age_entry.get())
        bmi      = float(bmi_entry.get())
        children = int(children_entry.get())

        sex_male  = 1 if gender_var.get() == "Male" else 0
        smoker_yes = 1 if smoker_var.get() == "Yes" else 0

        region           = region_var.get()
        region_northwest = 1 if region == "Northwest" else 0
        region_southeast = 1 if region == "Southeast" else 0
        region_southwest = 1 if region == "Southwest" else 0

        sample = pd.DataFrame([[
            age, bmi, children,
            sex_male, smoker_yes,
            region_northwest, region_southeast, region_southwest
        ]], columns=columns)

        prediction = model.predict(sample)[0]

        result_frame.pack(pady=20, fill='x', padx=30)
        result_label.config(text=f"₹{prediction:,.2f}")
        predict_btn.config(text="Predict Premium", state="normal")

    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numeric values.")
        predict_btn.config(text="Predict Premium", state="normal")


def start_prediction():
    threading.Thread(target=predict_premium, daemon=True).start()

# ── Helper: labeled text entry ───────────────────────────────────────────────
def create_input_field(parent, label_text, row):
    tk.Label(
        parent, text=label_text,
        font=("Segoe UI", 10),
        bg=COLORS['card'], fg=COLORS['text_light']
    ).grid(row=row, column=0, sticky='w', pady=(15, 5))

    entry = tk.Entry(
        parent,
        font=("Segoe UI", 11),
        bg='#f8fafc', fg=COLORS['text'],
        relief='flat',
        highlightthickness=1,
        highlightbackground=COLORS['border'],
        highlightcolor=COLORS['primary']
    )
    entry.grid(row=row + 1, column=0, sticky='ew', ipady=8)
    return entry

# ── Helper: radio button group ───────────────────────────────────────────────
def create_radio_group(parent, label_text, options, variable, row):
    tk.Label(
        parent, text=label_text,
        font=("Segoe UI", 10),
        bg=COLORS['card'], fg=COLORS['text_light']
    ).grid(row=row, column=0, sticky='w', pady=(15, 5))

    frame = tk.Frame(parent, bg=COLORS['card'])
    frame.grid(row=row + 1, column=0, sticky='w')

    for opt in options:
        tk.Radiobutton(
            frame, text=opt,
            variable=variable, value=opt,
            font=("Segoe UI", 10),
            bg=COLORS['card'], fg=COLORS['text'],
            selectcolor=COLORS['card'],
            activebackground=COLORS['card']
        ).pack(side='left', padx=(0, 15))

# ── Main window ──────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Health Insurance Premium Predictor")
root.geometry("420x720")
root.configure(bg=COLORS['bg'])
root.resizable(False, False)

# Container
container = tk.Frame(root, bg=COLORS['bg'])
container.pack(fill='both', expand=True, padx=20, pady=20)

# Header
tk.Label(
    container,
    text="Health Insurance\nPremium Predictor",
    font=("Segoe UI", 20, "bold"),
    bg=COLORS['bg'], fg=COLORS['text'],
    justify='center'
).pack(pady=(0, 5))

tk.Label(
    container,
    text="Enter your details to estimate your premium",
    font=("Segoe UI", 10),
    bg=COLORS['bg'], fg=COLORS['text_light']
).pack(pady=(0, 20))

# Card frame
card = tk.Frame(
    container,
    bg=COLORS['card'],
    highlightbackground=COLORS['border'],
    highlightthickness=1
)
card.pack(fill='x', padx=5)

inner_card = tk.Frame(card, bg=COLORS['card'])
inner_card.pack(fill='x', padx=25, pady=20)
inner_card.columnconfigure(0, weight=1)

# Input fields
age_entry      = create_input_field(inner_card, "Age", 0)
bmi_entry      = create_input_field(inner_card, "BMI", 2)
children_entry = create_input_field(inner_card, "Number of Children", 4)

# Radio groups
gender_var = tk.StringVar(value="Male")
create_radio_group(inner_card, "Gender", ["Male", "Female"], gender_var, 6)

smoker_var = tk.StringVar(value="No")
create_radio_group(inner_card, "Smoker", ["Yes", "No"], smoker_var, 8)

region_var = tk.StringVar(value="Southeast")
create_radio_group(
    inner_card, "Region",
    ["Northwest", "Southeast", "Southwest", "Northeast"],
    region_var, 10
)

# Predict button
predict_btn = tk.Button(
    container,
    text="Predict Premium",
    command=start_prediction,
    font=("Segoe UI", 12, "bold"),
    bg=COLORS['primary'], fg="white",
    activebackground=COLORS['primary_hover'],
    activeforeground="white",
    relief='flat',
    cursor='hand2',
    pady=12
)
predict_btn.pack(fill='x', padx=5, pady=(25, 0))

# Result frame (hidden initially)
result_frame = tk.Frame(container, bg=COLORS['success'])
result_frame.pack_forget()

tk.Label(
    result_frame,
    text="Estimated Annual Premium",
    font=("Segoe UI", 10),
    bg=COLORS['success'], fg="white"
).pack(pady=(15, 5))

result_label = tk.Label(
    result_frame,
    text="",
    font=("Segoe UI", 24, "bold"),
    bg=COLORS['success'], fg="white"
)
result_label.pack(pady=(0, 15))

# ── Run ──────────────────────────────────────────────────────────────────────
root.mainloop()