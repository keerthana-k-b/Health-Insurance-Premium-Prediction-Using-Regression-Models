import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import pandas as pd
import threading
import time

# ── Load model ───────────────────────────────────────────────────────────────
model   = joblib.load("insurance_model.pkl")
columns = joblib.load("model_columns.pkl")
INR_TO_USD = 0.012

# ── Palette ───────────────────────────────────────────────────────────────────
C = {
    'bg'       : '#07061a',
    'card'     : '#110f2e',
    'card2'    : '#1a1840',
    'card3'    : '#211e4d',
    'white'    : '#FFFFFF',
    'w80'      : '#FFFFFFCC',
    'w55'      : '#FFFFFF8C',
    'w30'      : '#FFFFFF4D',
    'w12'      : '#FFFFFF1F',
    'purple'   : '#8b5cf6',
    'purple_d' : '#7c3aed',
    'purple_l' : '#c4b5fd',
    'blue'     : '#3b82f6',
    'blue_l'   : '#93c5fd',
    'pink'     : '#ec4899',
    'pink_l'   : '#f9a8d4',
    'teal'     : '#14b8a6',
    'teal_l'   : '#5eead4',
    'green'    : '#10b981',
    'green_l'  : '#6ee7b7',
    'red'      : '#f87171',
    'border'   : '#ffffff18',
    'border2'  : '#ffffff30',
    'divider'  : '#ffffff0f',
}
PAD = 28


# ══════════════════════════════════════════════════════════════════════════════
# PILL SELECTOR  — crystal clear selected vs unselected
# ══════════════════════════════════════════════════════════════════════════════
class PillSelector(tk.Frame):
    def __init__(self, parent, options, variable,
                 active_bg, active_fg, active_border,
                 idle_bg, idle_fg,
                 **kw):
        super().__init__(parent, bg=parent['bg'], **kw)
        self.var           = variable
        self.active_bg     = active_bg
        self.active_fg     = active_fg
        self.active_border = active_border
        self.idle_bg       = idle_bg
        self.idle_fg       = idle_fg
        self.btns          = {}
        self._build(options)
        variable.trace_add('write', lambda *a: self._refresh())

    def _build(self, options):
        for opt in options:
            # each pill is a canvas so we can draw a rounded rect
            pf = tk.Frame(self, bg=self['bg'], cursor='hand2')
            pf.pack(side='left', padx=(0, 8))

            lbl = tk.Label(pf, text=opt,
                           font=("Segoe UI", 10, "bold"),
                           padx=20, pady=8,
                           cursor='hand2')
            lbl.pack()

            for w in (pf, lbl):
                w.bind("<Button-1>", lambda e, o=opt: self.var.set(o))
                w.bind("<Enter>",    lambda e, o=opt: self._on_enter(o))
                w.bind("<Leave>",    lambda e, o=opt: self._on_leave(o))

            self.btns[opt] = (pf, lbl)
        self._refresh()

    def _style(self, opt, bg, fg, border):
        pf, lbl = self.btns[opt]
        pf.config(bg=bg,
                  highlightbackground=border,
                  highlightthickness=2)
        lbl.config(bg=bg, fg=fg)

    def _refresh(self):
        active = self.var.get()
        for opt in self.btns:
            if opt == active:
                self._style(opt,
                            self.active_bg,
                            self.active_fg,
                            self.active_border)
            else:
                self._style(opt,
                            self.idle_bg,
                            self.idle_fg,
                            C['border'])

    def _on_enter(self, opt):
        if self.var.get() != opt:
            pf, lbl = self.btns[opt]
            pf.config(bg=C['card3'], highlightbackground=C['border2'])
            lbl.config(bg=C['card3'], fg=C['w80'])

    def _on_leave(self, opt):
        self._refresh()


# ══════════════════════════════════════════════════════════════════════════════
# ROOT
# ══════════════════════════════════════════════════════════════════════════════
root = tk.Tk()
root.title("Health Insurance — Premium Predictor")
root.geometry("680x920")
root.configure(bg=C['bg'])
root.resizable(True, True)

# ── Gradient BG ───────────────────────────────────────────────────────────────
bg_cv = tk.Canvas(root, bg=C['bg'], highlightthickness=0)
bg_cv.place(x=0, y=0, relwidth=1, relheight=1)

def draw_bg(e=None):
    bg_cv.delete("all")
    w = root.winfo_width()  or 680
    h = root.winfo_height() or 920
    for i in range(60):
        t = i / 60
        r = int(0x07 + t * (0x11 - 0x07))
        g = int(0x06 + t * (0x0f - 0x06))
        b = int(0x1a + t * (0x2e - 0x1a))
        bg_cv.create_rectangle(0, i*(h//60), w, (i+1)*(h//60)+2,
                                fill=f'#{r:02x}{g:02x}{b:02x}', outline='')
    # soft orbs
    bg_cv.create_oval(-140,-140, 280, 280,  fill='#7c3aed12', outline='')
    bg_cv.create_oval(w-320,h-320, w+80,h+80, fill='#3b82f610', outline='')
    bg_cv.create_oval(w-160,-80, w+60,160,  fill='#14b8a60c', outline='')

root.bind("<Configure>", draw_bg)
draw_bg()

# ── ttk styles ────────────────────────────────────────────────────────────────
sty = ttk.Style()
sty.theme_use('clam')
sty.configure("TProgressbar",
               troughcolor='#ffffff15', background=C['purple'],
               thickness=4)
sty.configure("Vertical.TScrollbar",
               background=C['card'], troughcolor=C['bg'],
               bordercolor=C['bg'], arrowcolor=C['w30'])

# ── Scrollable canvas ─────────────────────────────────────────────────────────
cv = tk.Canvas(root, bg=C['bg'], highlightthickness=0)
sb = ttk.Scrollbar(root, orient="vertical", command=cv.yview)
cv.configure(yscrollcommand=sb.set)
sb.pack(side='right', fill='y')
cv.pack(side='left', fill='both', expand=True)

main = tk.Frame(cv, bg=C['bg'])
cw   = cv.create_window((0,0), window=main, anchor='nw')
main.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
cv.bind("<Configure>",   lambda e: cv.itemconfig(cw, width=e.width))
cv.bind_all("<MouseWheel>",
            lambda e: cv.yview_scroll(int(-1*(e.delta/120)), "units"))


# ══════════════════════════════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════════════════════════════
hdr = tk.Frame(main, bg=C['bg'])
hdr.pack(fill='x', padx=PAD, pady=(36, 4))

# icon badge
ic = tk.Canvas(hdr, width=64, height=64, bg=C['bg'], highlightthickness=0)
ic.pack(side='left', padx=(0,18))
ic.create_oval(0,0,64,64, fill='#2d1b69', outline='#8b5cf6', width=2)
ic.create_oval(6,6,58,58, fill='#4c1d95', outline='')
ic.create_text(32,33, text="🏥", font=("Segoe UI Emoji",24))

tf = tk.Frame(hdr, bg=C['bg'])
tf.pack(side='left', anchor='w')
tk.Label(tf, text="Health Insurance",
         font=("Segoe UI", 26, "bold"),
         bg=C['bg'], fg=C['white']).pack(anchor='w')

sub_f = tk.Frame(tf, bg=C['bg'])
sub_f.pack(anchor='w')
tk.Label(sub_f, text="Premium",
         font=("Segoe UI", 13, "bold"),
         bg=C['bg'], fg=C['purple_l']).pack(side='left')
tk.Label(sub_f, text="  Predictor",
         font=("Segoe UI", 13),
         bg=C['bg'], fg=C['w55']).pack(side='left')

tk.Label(main,
         text="Get instant AI-powered premium estimates based on your profile",
         font=("Segoe UI", 9),
         bg=C['bg'], fg=C['w30']).pack(anchor='w', padx=PAD, pady=(2,20))

# divider
dv = tk.Canvas(main, height=1, bg=C['bg'], highlightthickness=0)
dv.pack(fill='x', padx=PAD, pady=(0,22))
dv.bind("<Configure>", lambda e: (
    dv.delete("all"),
    dv.create_line(0,0,e.width,0, fill=C['divider'])
))


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def glass_card(parent, top=0):
    f = tk.Frame(parent, bg=C['card'],
                 highlightbackground=C['border'],
                 highlightthickness=1)
    f.pack(fill='x', padx=PAD, pady=(top,0))
    return f

def sec_head(card, dot_color, title):
    f = tk.Frame(card, bg=C['card'])
    f.pack(fill='x', padx=22, pady=(20,2))
    # colored dot
    dot = tk.Canvas(f, width=10, height=10,
                    bg=C['card'], highlightthickness=0)
    dot.pack(side='left', padx=(0,8), pady=(2,0))
    dot.create_oval(0,0,10,10, fill=dot_color, outline='')
    tk.Label(f, text=title,
             font=("Segoe UI", 11, "bold"),
             bg=C['card'], fg=C['white']).pack(side='left')
    # line
    line = tk.Frame(f, bg=dot_color, height=1)
    line.pack(side='left', fill='x', expand=True, padx=(12,0), pady=(6,0))

def field(card, label, hint=""):
    wrap = tk.Frame(card, bg=C['card'])
    wrap.pack(fill='x', padx=22, pady=(12,0))

    tk.Label(wrap, text=label.upper(),
             font=("Segoe UI", 8, "bold"),
             bg=C['card'], fg=C['w30'],
             letterSpacing=2).pack(anchor='w')

    ef = tk.Frame(wrap, bg=C['card2'],
                  highlightbackground=C['border'],
                  highlightthickness=1)
    ef.pack(fill='x', pady=(5,0))

    e = tk.Entry(ef, font=("Segoe UI", 12),
                 bg=C['card2'], fg=C['white'],
                 insertbackground=C['purple_l'],
                 relief='flat', bd=10)
    e.pack(fill='x', ipady=5)

    if hint:
        e.insert(0, hint); e.config(fg=C['w30'])
        def fi(ev):
            if e.get()==hint: e.delete(0,'end'); e.config(fg=C['white'])
        def fo(ev):
            if not e.get(): e.insert(0,hint); e.config(fg=C['w30'])
        e.bind("<FocusIn>",fi); e.bind("<FocusOut>",fo)

    e.bind("<FocusIn>",  lambda ev: ef.config(highlightbackground='#8b5cf680', highlightthickness=1))
    e.bind("<FocusOut>", lambda ev: ef.config(highlightbackground=C['border'],  highlightthickness=1))
    return e, hint

def pill_row(card, label, options, var,
             active_bg, active_fg, active_border,
             idle_bg=None):
    wrap = tk.Frame(card, bg=C['card'])
    wrap.pack(fill='x', padx=22, pady=(14,0))

    tk.Label(wrap, text=label.upper(),
             font=("Segoe UI", 8, "bold"),
             bg=C['card'], fg=C['w30']).pack(anchor='w', pady=(0,7))

    ps = PillSelector(
        wrap, options, var,
        active_bg     = active_bg,
        active_fg     = active_fg,
        active_border = active_border,
        idle_bg       = idle_bg or C['card2'],
        idle_fg       = C['w55'],
    )
    ps.config(bg=C['card'])
    ps.pack(anchor='w')


# ══════════════════════════════════════════════════════════════════════════════
# CARD 1 — Personal Info
# ══════════════════════════════════════════════════════════════════════════════
c1 = glass_card(main, top=0)
sec_head(c1, C['purple'], "Personal Information")
age_e, age_h = field(c1, "Age",                   "Enter your age")
bmi_e, bmi_h = field(c1, "Body Mass Index (BMI)", "Enter your BMI")
chd_e, chd_h = field(c1, "Number of Children",    "e.g.  0, 1, 2 …")
tk.Frame(c1, bg=C['card'], height=20).pack()

# ══════════════════════════════════════════════════════════════════════════════
# CARD 2 — Lifestyle  (beautiful pill selectors)
# ══════════════════════════════════════════════════════════════════════════════
c2 = glass_card(main, top=14)
sec_head(c2, C['teal'], "Lifestyle Details")

gender_var = tk.StringVar(value="Male")
pill_row(c2, "Gender", ["  Male  ", "  Female  "], gender_var,
         active_bg='#4c1d95', active_fg=C['purple_l'],
         active_border='#8b5cf6')

smoker_var = tk.StringVar(value="No")
pill_row(c2, "Smoking Status", ["  Yes  ", "  No  "], smoker_var,
         active_bg='#831843', active_fg=C['pink_l'],
         active_border='#ec4899')

region_var = tk.StringVar(value="Southeast")
pill_row(c2, "Region",
         ["  Northwest  ", "  Southeast  ", "  Southwest  "],
         region_var,
         active_bg='#134e4a', active_fg=C['teal_l'],
         active_border='#14b8a6')

tk.Frame(c2, bg=C['card'], height=20).pack()

# ══════════════════════════════════════════════════════════════════════════════
# PREDICT BUTTON
# ══════════════════════════════════════════════════════════════════════════════
btn_wrap = tk.Frame(main, bg=C['bg'])
btn_wrap.pack(fill='x', padx=PAD, pady=(20,0))

predict_btn = tk.Button(
    btn_wrap,
    text="✦   Predict My Premium",
    font=("Segoe UI", 13, "bold"),
    bg='#5b21b6', fg=C['white'],
    activebackground='#4c1d95',
    activeforeground=C['white'],
    relief='flat', cursor='hand2',
    pady=16, bd=0
)
predict_btn.pack(fill='x')
predict_btn.bind("<Enter>", lambda e: predict_btn.config(bg='#4c1d95'))
predict_btn.bind("<Leave>", lambda e: predict_btn.config(bg='#5b21b6'))

# ── Progress ──────────────────────────────────────────────────────────────────
progress_var = tk.IntVar()
progress_bar = ttk.Progressbar(main, variable=progress_var,
                                maximum=100, mode='determinate')
status_lbl = tk.Label(main, text="",
                       font=("Segoe UI", 9, "italic"),
                       bg=C['bg'], fg=C['green'])
status_lbl.pack(pady=(8,0))


# ══════════════════════════════════════════════════════════════════════════════
# RESULT CARD
# ══════════════════════════════════════════════════════════════════════════════
res_outer = tk.Frame(main, bg=C['bg'])

res_card = tk.Frame(res_outer, bg=C['card'],
                     highlightbackground='#8b5cf640',
                     highlightthickness=1)
res_card.pack(fill='x')

# top accent bar
tk.Frame(res_card, bg=C['purple'], height=3).pack(fill='x')

tk.Label(res_card, text="Estimated Annual Premium",
         font=("Segoe UI", 13, "bold"),
         bg=C['card'], fg=C['white']).pack(pady=(18,4))

tk.Frame(res_card, bg=C['w12'], height=1).pack(fill='x', padx=22)

cur_row = tk.Frame(res_card, bg=C['card'])
cur_row.pack(fill='x', padx=22, pady=(16,20))

# INR
inr_box = tk.Frame(cur_row, bg=C['card2'],
                    highlightbackground='#8b5cf640',
                    highlightthickness=1)
inr_box.pack(side='left', expand=True, fill='both', padx=(0,8))
tk.Frame(inr_box, bg=C['purple'], height=2).pack(fill='x')
tk.Label(inr_box, text="INDIAN RUPEE (INR)",
         font=("Segoe UI", 8, "bold"),
         bg=C['card2'], fg=C['w30']).pack(pady=(12,2))
inr_lbl = tk.Label(inr_box, text="₹  —",
                    font=("Segoe UI", 24, "bold"),
                    bg=C['card2'], fg=C['purple_l'])
inr_lbl.pack(pady=(0,14))

# USD
usd_box = tk.Frame(cur_row, bg=C['card2'],
                    highlightbackground='#10b98140',
                    highlightthickness=1)
usd_box.pack(side='left', expand=True, fill='both', padx=(8,0))
tk.Frame(usd_box, bg=C['green'], height=2).pack(fill='x')
tk.Label(usd_box, text="US DOLLAR (USD)",
         font=("Segoe UI", 8, "bold"),
         bg=C['card2'], fg=C['w30']).pack(pady=(12,2))
usd_lbl = tk.Label(usd_box, text="$  —",
                    font=("Segoe UI", 24, "bold"),
                    bg=C['card2'], fg=C['green_l'])
usd_lbl.pack(pady=(0,14))

tk.Label(res_card,
         text="🔔  Estimates are based on ML model predictions and may vary "
              "with individual circumstances.",
         font=("Segoe UI", 8),
         bg=C['card'], fg=C['w30'],
         wraplength=580, justify='left').pack(padx=22, pady=(0,18), anchor='w')

tk.Frame(main, bg=C['bg'], height=30).pack()


# ══════════════════════════════════════════════════════════════════════════════
# PREDICTION LOGIC
# ══════════════════════════════════════════════════════════════════════════════
def clean(e, h):
    v = e.get().strip()
    return "" if v == h else v

def predict_premium():
    try:
        progress_var.set(0)
        progress_bar.pack(fill='x', padx=PAD, pady=(8,0))
        status_lbl.config(text="⏳  Analysing your profile...", fg=C['blue_l'])
        root.update()

        for i in range(0, 101, 5):
            progress_var.set(i); root.update(); time.sleep(0.022)

        av = clean(age_e, age_h)
        bv = clean(bmi_e, bmi_h)
        cv2= clean(chd_e, chd_h)
        if not av or not bv or not cv2:
            raise ValueError("empty")

        age      = int(av)
        bmi      = float(bv)
        children = int(cv2)

        # strip padding spaces from pill values
        sex_male   = 1 if gender_var.get().strip() == "Male"      else 0
        smoker_yes = 1 if smoker_var.get().strip()  == "Yes"       else 0
        reg        = region_var.get().strip()
        reg_nw     = 1 if reg == "Northwest" else 0
        reg_se     = 1 if reg == "Southeast" else 0
        reg_sw     = 1 if reg == "Southwest" else 0

        sample = pd.DataFrame([[
            age, bmi, children,
            sex_male, smoker_yes,
            reg_nw, reg_se, reg_sw
        ]], columns=columns)

        pred = model.predict(sample)[0]
        usd  = pred * INR_TO_USD

        inr_lbl.config(text=f"₹  {pred:,.2f}")
        usd_lbl.config(text=f"$  {usd:,.2f}")
        res_outer.pack(fill='x', padx=PAD, pady=(16,0))
        status_lbl.config(text="✓  Prediction completed successfully",
                           fg=C['green'])

    except ValueError:
        messagebox.showerror("Input Error",
                             "Please fill all fields with valid numbers.")
        status_lbl.config(text="✗  Please check your input values", fg=C['red'])
    except Exception as ex:
        messagebox.showerror("Error", str(ex))
        status_lbl.config(text="✗  An error occurred", fg=C['red'])
    finally:
        predict_btn.config(text="✦   Predict My Premium", state="normal")
        progress_var.set(100)

def start_prediction():
    predict_btn.config(text="Calculating...", state="disabled")
    threading.Thread(target=predict_premium, daemon=True).start()

predict_btn.config(command=start_prediction)
root.mainloop()