import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import pandas as pd
import threading
import time

# ── Load model ───────────────────────────────────────────────────────────────
model   = joblib.load("insurance_model.pkl")
columns = joblib.load("model_columns.pkl")

# ── Color palette (matched from screenshots) ─────────────────────────────────
COLORS = {
    'primary'       : '#3B3BB3',
    'primary_dark'  : '#2D2D9A',
    'white'         : '#FFFFFF',
    'bg'            : '#FFFFFF',
    'card_bg'       : '#FFFFFF',
    'text'          : '#1A1A2E',
    'text_light'    : '#6B7280',
    'section_color' : '#3B3BB3',
    'border'        : '#E5E7EB',
    'input_bg'      : '#F9FAFB',
    'input_border'  : '#D1D5DB',
    'success'       : '#10B981',
    'error'         : '#DC2626',
    'result_bg'     : '#F8F8FF',
    'inr_blue'      : '#3B3BB3',
    'usd_green'     : '#10B981',
    'progress_bg'   : '#E5E7EB',
    'header_sub'    : '#9999CC',
    'header_tag'    : '#7777BB',
}

INR_TO_USD = 0.012

# ════════════════════════════════════════════════════════════════════════════
# ROOT WINDOW
# ════════════════════════════════════════════════════════════════════════════
root = tk.Tk()
root.title("Insurance Premium Predictor")
root.geometry("720x800")
root.configure(bg=COLORS['bg'])
root.resizable(True, True)

# ════════════════════════════════════════════════════════════════════════════
# HEADER BANNER
# ════════════════════════════════════════════════════════════════════════════
header_outer = tk.Frame(root, bg=COLORS['primary'])
header_outer.pack(fill='x', side='top')

header_inner = tk.Frame(header_outer, bg=COLORS['primary'])
header_inner.pack(fill='x', padx=25, pady=15)

# Icon box
icon_box = tk.Frame(
    header_inner, bg=COLORS['primary'],
    highlightbackground='#6666CC',
    highlightthickness=2,
    width=56, height=56
)
icon_box.pack(side='left', padx=(0, 18))
icon_box.pack_propagate(False)
tk.Label(
    icon_box, text="✚",
    font=("Segoe UI", 20, "bold"),
    bg=COLORS['primary'], fg=COLORS['white']
).place(relx=0.5, rely=0.5, anchor='center')

# Title block
title_block = tk.Frame(header_inner, bg=COLORS['primary'])
title_block.pack(side='left', anchor='w')

tk.Label(
    title_block, text="Health Insurance",
    font=("Segoe UI", 22, "bold"),
    bg=COLORS['primary'], fg=COLORS['white']
).pack(anchor='w')

tk.Label(
    title_block, text="Premium Predictor",
    font=("Segoe UI", 12),
    bg=COLORS['primary'], fg=COLORS['header_sub']
).pack(anchor='w')

tk.Label(
    header_inner,
    text="Get instant premium estimates with AI-powered predictions",
    font=("Segoe UI", 9),
    bg=COLORS['primary'], fg=COLORS['header_tag']
).pack(side='bottom', anchor='w', pady=(6, 0))

# ════════════════════════════════════════════════════════════════════════════
# SCROLLABLE CANVAS
# ════════════════════════════════════════════════════════════════════════════
scroll_frame = tk.Frame(root, bg=COLORS['bg'])
scroll_frame.pack(fill='both', expand=True)

canvas = tk.Canvas(scroll_frame, bg=COLORS['bg'], highlightthickness=0)
scrollbar = ttk.Scrollbar(scroll_frame, orient='vertical', command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side='right', fill='y')
canvas.pack(side='left', fill='both', expand=True)

content = tk.Frame(canvas, bg=COLORS['bg'])
win_id = canvas.create_window((0, 0), window=content, anchor='nw')

def on_content_resize(e):
    canvas.configure(scrollregion=canvas.bbox('all'))

def on_canvas_resize(e):
    canvas.itemconfig(win_id, width=e.width)

content.bind('<Configure>', on_content_resize)
canvas.bind('<Configure>', on_canvas_resize)

def on_mousewheel(e):
    canvas.yview_scroll(int(-1 * (e.delta / 120)), 'units')
canvas.bind_all('<MouseWheel>', on_mousewheel)

# ════════════════════════════════════════════════════════════════════════════
# FORM CARD
# ════════════════════════════════════════════════════════════════════════════
card = tk.Frame(
    content, bg=COLORS['card_bg'],
    highlightbackground=COLORS['border'],
    highlightthickness=1
)
card.pack(fill='x', padx=22, pady=22)

# ── Section title helper ──────────────────────────────────────────────────────
def add_section_title(parent, text):
    row = tk.Frame(parent, bg=COLORS['card_bg'])
    row.pack(fill='x', padx=35, pady=(28, 6))
    tk.Label(
        row, text=text,
        font=("Segoe UI", 13, "bold"),
        bg=COLORS['card_bg'], fg=COLORS['section_color']
    ).pack(side='left')
    tk.Frame(row, bg=COLORS['section_color'], height=2, width=55).pack(
        side='left', padx=(12, 0), pady=(9, 0)
    )

# ── Entry field helper ────────────────────────────────────────────────────────
def add_entry(parent, label):
    wrap = tk.Frame(parent, bg=COLORS['card_bg'])
    wrap.pack(fill='x', padx=35, pady=(10, 0))
    tk.Label(
        wrap, text=label,
        font=("Segoe UI", 10),
        bg=COLORS['card_bg'], fg=COLORS['text_light']
    ).pack(anchor='w')
    e = tk.Entry(
        wrap,
        font=("Segoe UI", 12),
        bg=COLORS['input_bg'], fg=COLORS['text'],
        relief='flat',
        highlightthickness=1,
        highlightbackground=COLORS['input_border'],
        highlightcolor=COLORS['primary']
    )
    e.pack(fill='x', ipady=8)
    tk.Frame(wrap, bg=COLORS['input_border'], height=1).pack(fill='x')
    return e

# ── Radio group helper ────────────────────────────────────────────────────────
def add_radio_group(parent, label, options, var):
    wrap = tk.Frame(parent, bg=COLORS['card_bg'])
    wrap.pack(fill='x', padx=35, pady=(14, 0))
    tk.Label(
        wrap, text=label,
        font=("Segoe UI", 10, "bold"),
        bg=COLORS['card_bg'], fg=COLORS['text']
    ).pack(anchor='w', pady=(0, 6))
    btn_row = tk.Frame(wrap, bg=COLORS['card_bg'])
    btn_row.pack(anchor='w')
    for opt in options:
        tk.Radiobutton(
            btn_row, text=opt,
            variable=var, value=opt,
            font=("Segoe UI", 10),
            bg=COLORS['card_bg'], fg=COLORS['text'],
            selectcolor=COLORS['primary'],
            activebackground=COLORS['card_bg'],
            cursor='hand2'
        ).pack(side='left', padx=(0, 22))

# ════════════════════════════════════════════════════════════════════════════
# SECTION 1 — Personal Information
# ════════════════════════════════════════════════════════════════════════════
add_section_title(card, "Personal Information")
age_entry      = add_entry(card, "Age")
bmi_entry      = add_entry(card, "Body Mass Index (BMI)")
children_entry = add_entry(card, "Number of Children")

# ════════════════════════════════════════════════════════════════════════════
# SECTION 2 — Lifestyle Details
# ════════════════════════════════════════════════════════════════════════════
add_section_title(card, "Lifestyle Details")

gender_var = tk.StringVar(value="Male")
add_radio_group(card, "Gender", ["Male", "Female"], gender_var)

smoker_var = tk.StringVar(value="No")
add_radio_group(card, "Do you smoke?", ["Yes", "No"], smoker_var)

region_var = tk.StringVar(value="Southeast")
add_radio_group(card, "Region", ["Northwest", "Southeast", "Southwest"], region_var)

# Separator line
tk.Frame(card, bg=COLORS['border'], height=1).pack(fill='x', padx=35, pady=22)

# ════════════════════════════════════════════════════════════════════════════
# PREDICT BUTTON
# ════════════════════════════════════════════════════════════════════════════
predict_btn = tk.Button(
    card,
    text="Predict Premium",
    font=("Segoe UI", 13, "bold"),
    bg=COLORS['primary'], fg=COLORS['white'],
    activebackground=COLORS['primary_dark'],
    activeforeground=COLORS['white'],
    relief='flat', cursor='hand2',
    pady=14
)
predict_btn.pack(fill='x', padx=100, pady=(0, 6))
predict_btn.bind('<Enter>', lambda e: predict_btn.config(bg=COLORS['primary_dark']))
predict_btn.bind('<Leave>', lambda e: predict_btn.config(bg=COLORS['primary']))

# ── Progress bar ──────────────────────────────────────────────────────────────
progress_var = tk.IntVar(value=0)

style = ttk.Style()
style.theme_use('clam')
style.configure(
    'Blue.Horizontal.TProgressbar',
    troughcolor=COLORS['progress_bg'],
    background=COLORS['primary'],
    thickness=7
)

progress_bar = ttk.Progressbar(
    card,
    variable=progress_var,
    maximum=100,
    mode='determinate',
    style='Blue.Horizontal.TProgressbar'
)

# ── Status label ──────────────────────────────────────────────────────────────
status_label = tk.Label(
    card, text="",
    font=("Segoe UI", 10),
    bg=COLORS['card_bg'], fg=COLORS['success']
)
status_label.pack(pady=(4, 0))

# ════════════════════════════════════════════════════════════════════════════
# RESULT CARD  (hidden initially)
# ════════════════════════════════════════════════════════════════════════════
result_outer = tk.Frame(
    card, bg=COLORS['result_bg'],
    highlightbackground=COLORS['border'],
    highlightthickness=1
)

tk.Label(
    result_outer,
    text="Estimated Annual Premium",
    font=("Segoe UI", 13, "bold"),
    bg=COLORS['result_bg'], fg=COLORS['text']
).pack(pady=(18, 12))

cur_row = tk.Frame(result_outer, bg=COLORS['result_bg'])
cur_row.pack(fill='x', padx=30, pady=(0, 18))

# INR column
inr_col = tk.Frame(cur_row, bg=COLORS['result_bg'])
inr_col.pack(side='left', expand=True, fill='both')
tk.Label(
    inr_col, text="INDIAN RUPEE (INR)",
    font=("Segoe UI", 8),
    bg=COLORS['result_bg'], fg=COLORS['text_light']
).pack()
inr_label = tk.Label(
    inr_col, text="₹ 0.00",
    font=("Segoe UI", 24, "bold"),
    bg=COLORS['result_bg'], fg=COLORS['inr_blue']
)
inr_label.pack(pady=(5, 0))

# Vertical divider
tk.Frame(cur_row, bg=COLORS['border'], width=1).pack(
    side='left', fill='y', pady=8, padx=8
)

# USD column
usd_col = tk.Frame(cur_row, bg=COLORS['result_bg'])
usd_col.pack(side='left', expand=True, fill='both')
tk.Label(
    usd_col, text="US DOLLAR (USD)",
    font=("Segoe UI", 8),
    bg=COLORS['result_bg'], fg=COLORS['text_light']
).pack()
usd_label = tk.Label(
    usd_col, text="$ 0.00",
    font=("Segoe UI", 24, "bold"),
    bg=COLORS['result_bg'], fg=COLORS['usd_green']
)
usd_label.pack(pady=(5, 0))

# Note
tk.Label(
    card,
    text="🔔  Note: Premium estimates are based on statistical analysis and may vary based on additional factors.",
    font=("Segoe UI", 8),
    bg=COLORS['card_bg'], fg=COLORS['text_light'],
    wraplength=600, justify='left'
).pack(padx=35, pady=(10, 22), anchor='w')

# ════════════════════════════════════════════════════════════════════════════
# PREDICTION LOGIC
# ════════════════════════════════════════════════════════════════════════════
def predict_premium():
    try:
        progress_var.set(0)
        progress_bar.pack(pady=(4, 0), fill='x', padx=100)
        status_label.config(text="")
        root.update()

        for i in range(0, 101, 4):
            progress_var.set(i)
            root.update()
            time.sleep(0.025)
        progress_var.set(100)
        root.update()

        age      = int(age_entry.get())
        bmi      = float(bmi_entry.get())
        children = int(children_entry.get())

        sex_male   = 1 if gender_var.get() == "Male" else 0
        smoker_yes = 1 if smoker_var.get() == "Yes"  else 0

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
        usd_val    = prediction * INR_TO_USD

        inr_label.config(text=f"₹ {prediction:,.2f}")
        usd_label.config(text=f"$ {usd_val:,.2f}")
        result_outer.pack(fill='x', padx=35, pady=(10, 0))

        status_label.config(
            text="✓  Prediction completed successfully",
            fg=COLORS['success']
        )

    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numeric values.")
        status_label.config(text="✗  Please check your input values", fg=COLORS['error'])
    except Exception as ex:
        messagebox.showerror("Error", f"An error occurred: {str(ex)}")
        status_label.config(text="✗  An error occurred", fg=COLORS['error'])
    finally:
        predict_btn.config(text="Predict Premium", state="normal")
        progress_bar.config(value=0)


def start_prediction():
    predict_btn.config(text="Processing...", state="disabled")
    status_label.config(text="Processing your request...", fg=COLORS['primary'])
    threading.Thread(target=predict_premium, daemon=True).start()


predict_btn.config(command=start_prediction)

# ── Run ───────────────────────────────────────────────────────────────────────
root.mainloop()