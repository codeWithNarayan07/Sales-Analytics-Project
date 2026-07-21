"""
Sales Performance & Business Insights
Dark Theme — Tkinter · SQL Server · Power BI
"""
import tkinter as tk
from tkinter import ttk, messagebox
import hashlib, json, os, threading, csv, re
from datetime import datetime, date

try:
    import pyodbc; PYODBC_AVAILABLE = True
except ImportError:
    PYODBC_AVAILABLE = False

try:
    import matplotlib; matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.ticker as mticker
    import matplotlib.patches as mpatches
    MPL_AVAILABLE = True
except ImportError:
    MPL_AVAILABLE = False

# ── Midnight Purple Palette ──────────────────────────────────────────────────
BG       = "#0B0B1F"
BG2      = "#14143A"
BG3      = "#1E1E4D"
SIDEBAR  = "#0F0F2D"
BORDER   = "#2A2A5A"
TEXT     = "#E5E7EB"
MUTED    = "#9CA3AF"
ACCENT   = "#7C3AED"
ACCENT2  = "#A78BFA"
GREEN    = "#34D399"
RED      = "#F87171"
ORANGE   = "#FBBF24"
PURPLE   = "#A78BFA"
TEAL     = "#22D3EE"
CYAN     = "#22D3EE"
ROW_ODD  = "#14143A"
ROW_EVEN = "#10102A"
ROW_SEL  = "#4C1D95"
HDR_BG   = "#0F0F2D"

# Chart colors
PBI_BG   = "#0B0B1F"
PBI_CARD = "#14143A"
PBI_LINE = "#22D3EE"
PBI_BLUE = "#7C3AED"

DB = dict(server="localhost\\SQLEXPRESS", database="SalesAnalysisDB")

CREATE_SALES = """
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='SalesData' AND xtype='U')
CREATE TABLE SalesData (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    OrderID NVARCHAR(50), OrderDate DATE, ShipDate DATE,
    ShipMode NVARCHAR(50), CustomerID NVARCHAR(50),
    CustomerName NVARCHAR(100), Segment NVARCHAR(50),
    City NVARCHAR(100), State NVARCHAR(100), Country NVARCHAR(100),
    Region NVARCHAR(50), ProductName NVARCHAR(255),
    Category NVARCHAR(100), SubCategory NVARCHAR(100),
    Sales DECIMAL(18,4), Quantity INT, Discount DECIMAL(5,4),
    Profit DECIMAL(18,4), ShippingCost DECIMAL(18,4),
    OrderPriority NVARCHAR(50), CreatedAt DATETIME DEFAULT GETDATE()
)"""

INSERT_SALES = """INSERT INTO SalesData
(OrderID,OrderDate,ShipDate,ShipMode,CustomerID,CustomerName,Segment,
 City,State,Country,Region,ProductName,Category,SubCategory,
 Sales,Quantity,Discount,Profit,ShippingCost,OrderPriority)
VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"""

USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")
LOCAL_CSV  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sales_data_local.csv")

def load_users():
    return json.load(open(USERS_FILE)) if os.path.exists(USERS_FILE) else {}
def save_users(u): json.dump(u, open(USERS_FILE,"w"), indent=2)
def hashpw(p): return hashlib.sha256(p.encode()).hexdigest()

def get_conn():
    if not PYODBC_AVAILABLE: raise RuntimeError("pyodbc not installed")
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={DB['server']};DATABASE={DB['database']};"
        "Trusted_Connection=yes;TrustServerCertificate=yes;")

def ensure_table():
    try: c=get_conn(); c.execute(CREATE_SALES); c.commit(); c.close()
    except: pass

# ── Style helpers ─────────────────────────────────────────────────────────────
def apply_styles():
    style = ttk.Style()
    style.theme_use("clam")
    # Treeview
    style.configure("Dark.Treeview",
                    background=ROW_ODD, foreground=TEXT,
                    rowheight=28, fieldbackground=ROW_ODD,
                    font=("Segoe UI",9), borderwidth=0)
    style.configure("Dark.Treeview.Heading",
                    background="#1E1E4D", foreground="#A78BFA",
                    font=("Segoe UI",9,"bold"), relief="flat", borderwidth=0)
    style.map("Dark.Treeview",
              background=[("selected","#4C1D95")],
              foreground=[("selected","#E5E7EB")])
    # Combobox — fix invisible text
    style.configure("Dark.TCombobox",
                    fieldbackground="#1E1E4D", background="#1E1E4D",
                    foreground="#E5E7EB", bordercolor="#2A2A5A",
                    arrowcolor="#A78BFA", selectbackground="#7C3AED",
                    selectforeground="#E5E7EB", insertcolor="#E5E7EB",
                    padding=5)
    style.map("Dark.TCombobox",
              fieldbackground=[("readonly","#1E1E4D")],
              foreground=[("readonly","#E5E7EB")],
              selectbackground=[("readonly","#7C3AED")],
              selectforeground=[("readonly","#E5E7EB")])
    # Scrollbar
    style.configure("Dark.Vertical.TScrollbar",
                    background=BG3, troughcolor=BG2,
                    bordercolor=BORDER, arrowcolor=MUTED)
    style.configure("Dark.Horizontal.TScrollbar",
                    background=BG3, troughcolor=BG2,
                    bordercolor=BORDER, arrowcolor=MUTED)

def dark_btn(parent, text, cmd, bg=ACCENT, fg=TEXT,
             font_size=10, padx=16, pady=7):
    b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg,
                  font=("Segoe UI",font_size,"bold"), relief="flat",
                  cursor="hand2", padx=padx, pady=pady, bd=0,
                  activebackground=bg, activeforeground=fg)
    def _li(e): b.config(bg=_ltn(bg))
    def _lo(e): b.config(bg=bg)
    b.bind("<Enter>",_li); b.bind("<Leave>",_lo)
    return b

def _ltn(h):
    try:
        h=h.lstrip("#"); r,g,b=int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)
        return "#{:02x}{:02x}{:02x}".format(min(r+25,255),min(g+25,255),min(b+25,255))
    except: return h

def dark_entry(parent, placeholder="", show=""):
    frm = tk.Frame(parent, bg=BG3,
                   highlightbackground=BORDER, highlightthickness=1)
    ent = tk.Entry(frm, bg=BG3, fg=MUTED if (placeholder and not show) else TEXT,
                   font=("Segoe UI",10), relief="flat", bd=0,
                   insertbackground=TEXT, show=show)
    if not show and placeholder:
        ent.insert(0, placeholder)
    ent.pack(padx=8, pady=6, fill="x")
    ent._ph = placeholder
    def fi(e):
        if not show and ent.get()==placeholder:
            ent.delete(0,"end"); ent.config(fg=TEXT)
        frm.config(highlightbackground=ACCENT2)
    def fo(e):
        if not show and not ent.get():
            ent.insert(0,placeholder); ent.config(fg=MUTED)
        frm.config(highlightbackground=BORDER)
    ent.bind("<FocusIn>",fi); ent.bind("<FocusOut>",fo)
    return frm, ent

def sec_lbl(parent, text):
    f = tk.Frame(parent, bg=SIDEBAR)
    f.pack(fill="x", padx=12, pady=(14,4))
    tk.Frame(f, bg="#7C3AED", width=3, height=14).pack(side="left")
    tk.Label(f, text=f"  {text}", bg=SIDEBAR, fg="#A78BFA",
             font=("Segoe UI",8,"bold")).pack(side="left")

# ════════════════════════════════════════════════════════════════════════════
# MAIN APP
# ════════════════════════════════════════════════════════════════════════════
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sales Performance & Business Insights  •  Data Analyst Project")
        self.geometry("1440x860")
        self.minsize(1100,660)
        self.configure(bg=BG)
        sw,sh=self.winfo_screenwidth(),self.winfo_screenheight()
        self.geometry(f"1440x860+{(sw-1440)//2}+{(sh-860)//2}")
        self.current_user = None
        apply_styles()
        self._build()
        self._show("home")
        ensure_table()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG2, height=52)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Frame(hdr, bg=BORDER, height=1).pack(side="bottom", fill="x")
        lr = tk.Frame(hdr, bg=BG2); lr.pack(side="left", padx=18)
        tk.Label(lr, text="◆", bg=BG2, fg="#A78BFA",
                 font=("Segoe UI",15)).pack(side="left")
        tk.Label(lr, text=" SalesIQ", bg=BG2, fg="#E5E7EB",
                 font=("Segoe UI",14,"bold")).pack(side="left")
        tk.Label(lr, text="  Analytics Suite", bg=BG2, fg="#4B4B7A",
                 font=("Segoe UI",9)).pack(side="left")
        tk.Frame(lr, bg="#7C3AED", width=2, height=22).pack(side="left", padx=14)
        tk.Label(lr, text="Data Analyst Project", bg=BG2, fg="#34D399",
                 font=("Segoe UI",8,"bold")).pack(side="left")
        rr = tk.Frame(hdr, bg=BG2); rr.pack(side="right", padx=18)
        for lbl,clr in [("Tkinter","#22D3EE"),("SQL Server","#FBBF24"),("Power BI","#34D399")]:
            tk.Label(rr, text=lbl, bg=BG2, fg=clr,
                     font=("Segoe UI",9,"bold")).pack(side="left", padx=10)
        self.user_lbl = tk.Label(hdr, text="● Not signed in",
                                  bg=BG2, fg="#F87171", font=("Segoe UI",9))
        self.user_lbl.pack(side="right", padx=8)

        # Body
        body = tk.Frame(self, bg=BG); body.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(body, bg=SIDEBAR, width=220)
        self.sidebar.pack(side="left", fill="y"); self.sidebar.pack_propagate(False)
        tk.Frame(body, bg=BORDER, width=1).pack(side="left", fill="y")
        self.content = tk.Frame(body, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

        # Status bar
        self.status = tk.StringVar(value="  Ready")
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", side="bottom")
        tk.Label(self, textvariable=self.status, bg=BG2, fg=MUTED,
                 font=("Segoe UI",9), anchor="w", padx=14
                 ).pack(fill="x", side="bottom")
        self._build_sidebar()

    def _build_sidebar(self):
        for w in self.sidebar.winfo_children(): w.destroy()
        sec_lbl(self.sidebar, "NAVIGATION")
        items = [("⌂  Home","home"),("i  About","about")]
        if self.current_user:
            items.append(("⊞  Data & Dashboard","main"))
        else:
            items.append(("⇒  Sign In","signin"))
        ap = getattr(self,"_active_page","home")
        for lbl,page in items:
            is_a = (page==ap)
            b = tk.Button(self.sidebar, text=f"  {lbl}",
                          bg=ACCENT if is_a else SIDEBAR,
                          fg=TEXT if is_a else MUTED,
                          font=("Segoe UI",10,"bold" if is_a else "normal"),
                          relief="flat", cursor="hand2",
                          anchor="w", padx=8, pady=9, bd=0, width=22,
                          command=lambda p=page: self._show(p),
                          activebackground=ACCENT, activeforeground=TEXT)
            b.pack(fill="x", padx=8, pady=1)

        sec_lbl(self.sidebar, "DATA PIPELINE")
        for num,lbl,clr in [("①","Tkinter UI","#22D3EE"),
                              ("②","SQL Server","#FBBF24"),
                              ("③","Power BI","#34D399")]:
            row = tk.Frame(self.sidebar, bg=SIDEBAR); row.pack(anchor="w", padx=16, pady=2)
            tk.Label(row, text=num+" ", bg=SIDEBAR, fg=clr,
                     font=("Segoe UI",10)).pack(side="left")
            tk.Label(row, text=lbl, bg=SIDEBAR, fg=MUTED,
                     font=("Segoe UI",10)).pack(side="left")
            if num!="③":
                tk.Label(self.sidebar, text="  ↓", bg=SIDEBAR, fg=BORDER,
                         font=("Segoe UI",9)).pack(anchor="w", padx=16)

        if self.current_user:
            sec_lbl(self.sidebar, "ACCOUNT")
            tk.Label(self.sidebar, text=f"● {self.current_user}",
                     bg=SIDEBAR, fg="#34D399",
                     font=("Segoe UI",10)).pack(anchor="w", padx=16, pady=2)
            dark_btn(self.sidebar, "Sign Out", self._signout,
                     bg=RED, pady=6).pack(anchor="w", padx=16, pady=8)

    def _signout(self):
        self.current_user = None
        self.user_lbl.config(text="● Not signed in", fg="#F87171")
        self._show("home")

    def _show(self, name):
        self._active_page = name
        for w in self.content.winfo_children(): w.destroy()
        {"home":HomePage,"about":AboutPage,
         "signin":SignInPage,"main":MainPage
         }.get(name,HomePage)(self.content, self)
        self.status.set(f"  {name.title()}")
        self._build_sidebar()

    def on_login(self, user):
        self.current_user = user
        self.user_lbl.config(text=f"● {user}", fg="#34D399")
        # FIX 1: Go directly to Dataset after login
        self._show("main")

# ════════════════════════════════════════════════════════════════════════════
# HOME PAGE
# ════════════════════════════════════════════════════════════════════════════
class HomePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#0B0B1F"); self.pack(fill="both", expand=True)
        self._draw_hero(app)
        self._draw_stats()
        self._draw_cards(app)
        self._draw_pipeline()

    def _draw_hero(self, app):
        # Hero canvas — Midnight Purple with animated geometric background
        hero = tk.Canvas(self, bg="#0B0B1F", height=340, highlightthickness=0)
        hero.pack(fill="x")

        def _paint(event=None):
            hero.delete("bg")
            w = hero.winfo_width() or 1200
            h = 340
            # Deep layered dark purple gradient
            layers = ["#0B0B1F","#0D0D24","#0F0F2A","#111130","#131338"]
            for i, clr in enumerate(layers):
                hero.create_rectangle(0, i*(h//len(layers)),
                                      w, (i+1)*(h//len(layers))+4,
                                      fill=clr, outline="", tags="bg")
            # Grid dot matrix — purple tinted
            for x in range(0, w, 55):
                for y in range(0, h, 55):
                    hero.create_oval(x-1,y-1,x+1,y+1,
                                     fill="#2A2A5A", outline="", tags="bg")
            # Large glowing orbs
            for cx,cy,r,fill_c,stroke_c in [
                (w*0.12, 170, 160, "#1A0A3E", "#7C3AED"),
                (w*0.88,  90, 120, "#0A1A3E", "#22D3EE"),
                (w*0.5,  300,  90, "#0A2A1A", "#34D399"),
                (w*0.35, 60,   70, "#1A1A40", "#A78BFA"),
            ]:
                # Outer glow ring
                hero.create_oval(cx-r-8,cy-r-8,cx+r+8,cy+r+8,
                                 fill="", outline=stroke_c+"33", width=2, tags="bg")
                hero.create_oval(cx-r,cy-r,cx+r,cy+r,
                                 fill=fill_c, outline=stroke_c, width=1, tags="bg")
            # Connecting lines (circuit-like)
            hero.create_line(0,  h//3, w*0.3, h//3,
                             fill="#2A2A5A", width=1, dash=(4,8), tags="bg")
            hero.create_line(w*0.7, h//2, w, h//2,
                             fill="#2A2A5A", width=1, dash=(4,8), tags="bg")
            # Top purple accent bar
            hero.create_rectangle(0,0,w,3, fill="#7C3AED", outline="", tags="bg")
            # Bottom cyan accent bar
            hero.create_rectangle(0,h-2,w,h, fill="#22D3EE", outline="", tags="bg")
            # Small accent diamonds
            for px,py in [(w*0.25,h*0.15),(w*0.75,h*0.7),(w*0.6,h*0.2)]:
                d=5
                hero.create_polygon(px,py-d, px+d,py, px,py+d, px-d,py,
                                    fill="#7C3AED", outline="", tags="bg")

        hero.bind("<Configure>", _paint)
        self.after(50, _paint)

        # Content overlay
        content = tk.Frame(self, bg="#0B0B1F")
        content.place(relx=0.5, rely=0, anchor="n", y=24, relwidth=0.68)

        # Badge
        badge = tk.Frame(content, bg="#1E1044",
                         highlightbackground="#7C3AED", highlightthickness=1)
        badge.pack(pady=(0,10))
        tk.Label(badge,
                 text="  ◆  Data Analyst Project  •  Intern Submission  •  2026  ◆  ",
                 bg="#1E1044", fg="#A78BFA",
                 font=("Segoe UI",9,"bold")).pack(padx=10, pady=5)

        # Title
        tk.Label(content, text="Sales Performance &",
                 bg="#0B0B1F", fg="#E5E7EB",
                 font=("Segoe UI",28,"bold")).pack()
        tk.Label(content, text="Business Insights",
                 bg="#0B0B1F", fg="#A78BFA",
                 font=("Segoe UI",28,"bold")).pack()

        tk.Label(content,
                 text="A full-stack Data Pipeline:  Tkinter  →  SQL Server  →  Power BI",
                 bg="#0B0B1F", fg="#9CA3AF",
                 font=("Segoe UI",11)).pack(pady=(10,4))

        # Purple divider
        div = tk.Frame(content, bg="#0B0B1F"); div.pack(fill="x", pady=8)
        tk.Frame(div, bg="#7C3AED", height=1).pack(fill="x", padx=60)

        tk.Label(content,
                 text="Track sales  ·  Analyse trends  ·  Generate insights  ·  Visualise in Power BI",
                 bg="#0B0B1F", fg="#6B7280",
                 font=("Segoe UI",10)).pack()

        # Buttons
        br = tk.Frame(content, bg="#0B0B1F"); br.pack(pady=18)
        b1 = tk.Button(br, text="  ⇒  Get Started  ",
                       command=lambda: app._show("signin"),
                       bg="#7C3AED", fg="white",
                       font=("Segoe UI",11,"bold"), relief="flat",
                       cursor="hand2", padx=22, pady=11, bd=0,
                       activebackground="#A78BFA", activeforeground="white")
        b1.pack(side="left", padx=8)
        b2 = tk.Button(br, text="  i  About Project  ",
                       command=lambda: app._show("about"),
                       bg="#14143A", fg="#9CA3AF",
                       font=("Segoe UI",11), relief="flat",
                       cursor="hand2", padx=22, pady=11, bd=0,
                       highlightbackground="#2A2A5A", highlightthickness=1,
                       activebackground="#1E1E4D", activeforeground="#E5E7EB")
        b2.pack(side="left", padx=8)

    def _draw_stats(self):
        tk.Frame(self, bg="#7C3AED", height=1).pack(fill="x")
        strip = tk.Frame(self, bg="#0F0F2D")
        strip.pack(fill="x")
        tk.Frame(self, bg="#2A2A5A", height=1).pack(fill="x")
        inner = tk.Frame(strip, bg="#0F0F2D"); inner.pack(pady=12)
        for val, lbl, clr in [
            ("51,291", "Dataset Rows",     "#34D399"),
            ("24",     "Data Fields",      "#22D3EE"),
            ("3",      "Power BI Pages",   "#FBBF24"),
            ("8",      "Dashboard Charts", "#A78BFA"),
            ("100%",   "SQL Connected",    "#34D399"),
        ]:
            cell = tk.Frame(inner, bg="#0F0F2D"); cell.pack(side="left", padx=28)
            tk.Label(cell, text=val, bg="#0F0F2D", fg=clr,
                     font=("Segoe UI",15,"bold")).pack()
            tk.Label(cell, text=lbl, bg="#0F0F2D", fg="#6B7280",
                     font=("Segoe UI",8)).pack()
            if lbl != "SQL Connected":
                tk.Frame(inner, bg="#2A2A5A", width=1).pack(side="left", fill="y", padx=4)

    def _draw_cards(self, app):
        cf = tk.Frame(self, bg="#0B0B1F"); cf.pack(pady=20, padx=36, fill="x")
        tk.Label(cf, text="TECH STACK", bg="#0B0B1F", fg="#4B4B7A",
                 font=("Segoe UI",8,"bold")).grid(row=0, column=0, columnspan=4,
                                                   sticky="w", pady=(0,10))
        specs = [
            ("Tkinter",    "Frontend UI",   "#22D3EE", "#071E26",
             "Desktop app  ·  Dark theme  ·  Live table"),
            ("SQL Server", "Data Backend",  "#FBBF24", "#261900",
             "SalesAnalysisDB  ·  pyodbc  ·  51K rows"),
            ("Power BI",   "Visualization", "#34D399", "#062A1A",
             "3 pages  ·  KPIs  ·  Live SQL data"),
            ("Python",     "Core Language", "#A78BFA", "#150A30",
             "v3.x  ·  Matplotlib  ·  threading"),
        ]
        for i,(lbl,sub,clr,bg_c,desc) in enumerate(specs):
            card = tk.Frame(cf, bg=bg_c,
                            highlightbackground=clr, highlightthickness=1)
            card.grid(row=1, column=i, padx=8, sticky="nsew", ipady=6)
            cf.columnconfigure(i, weight=1)
            tk.Frame(card, bg=clr, height=3).pack(fill="x")
            tk.Label(card, text=lbl, bg=bg_c, fg=clr,
                     font=("Segoe UI",14,"bold")).pack(pady=(14,2))
            tk.Label(card, text=sub, bg=bg_c, fg="#E5E7EB",
                     font=("Segoe UI",10,"bold")).pack()
            tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=16, pady=8)
            tk.Label(card, text=desc, bg=bg_c, fg="#9CA3AF",
                     font=("Segoe UI",9), justify="center").pack(padx=12, pady=(0,16))

    def _draw_pipeline(self):
        tk.Frame(self, bg="#2A2A5A", height=1).pack(fill="x")
        pipe = tk.Frame(self, bg="#0F0F2D")
        pipe.pack(fill="x", pady=0)
        inner = tk.Frame(pipe, bg="#0F0F2D"); inner.pack(pady=12)
        tk.Label(inner, text="DATA PIPELINE:", bg="#0F0F2D", fg="#4B4B7A",
                 font=("Segoe UI",8,"bold")).pack(side="left", padx=(20,12))
        steps = [
            ("User Input",   "#A78BFA"),
            ("→",            "#2A2A5A"),
            ("Tkinter Form", "#22D3EE"),
            ("→",            "#2A2A5A"),
            ("pyodbc",       "#FBBF24"),
            ("→",            "#2A2A5A"),
            ("SQL Server",   "#34D399"),
            ("→",            "#2A2A5A"),
            ("Power BI",     "#A78BFA"),
            ("→",            "#2A2A5A"),
            ("Insights",     "#F87171"),
        ]
        for txt, clr in steps:
            tk.Label(inner, text=txt, bg="#0F0F2D", fg=clr,
                     font=("Segoe UI",9,"bold" if txt!="→" else "normal")
                     ).pack(side="left", padx=3)

# ════════════════════════════════════════════════════════════════════════════
# ABOUT PAGE
# ════════════════════════════════════════════════════════════════════════════
class AboutPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#0B0B1F"); self.pack(fill="both", expand=True)
        # FIX 5: Use proper scrollable canvas
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        inner = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0,0), window=inner, anchor="nw")
        def _cfg(e): canvas.itemconfig(win_id, width=e.width)
        canvas.bind("<Configure>", _cfg)
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(-1*(e.delta//120),"units"))
        # Content
        pad = tk.Frame(inner, bg=BG); pad.pack(padx=50, pady=30, fill="x")
        tk.Label(pad, text="About This Project", bg=BG, fg=TEXT,
                 font=("Segoe UI",18,"bold")).pack(anchor="w")
        tk.Frame(pad, bg="#7C3AED", height=2, width=60).pack(anchor="w", pady=(4,20))
        sections = [
            ("Project Overview", CYAN,
             "A full-stack Data Analyst project demonstrating a complete data pipeline: "
             "Tkinter desktop UI for data entry → SQL Server for storage → "
             "Power BI for visualization and business insights."),
            ("Frontend — Python Tkinter", ACCENT2,
             "Professional dark-themed desktop application with left sidebar navigation, "
             "live 51,291-row dataset table, data entry form with instant append on submit, "
             "and an interactive dashboard mirroring the Power BI report layout."),
            ("Backend — SQL Server (SSMS)", ORANGE,
             "All sales records are automatically inserted into SalesAnalysisDB via pyodbc. "
             "The Global_Superstore2 table (51,291 rows) and SalesData table (new entries) "
             "are both accessible from the UI and Power BI."),
            ("Dashboard — Matplotlib Charts", GREEN,
             "Charts match the Power BI dashboard: KPI cards (Total Sales, Profit, Orders, Quantity), "
             "Sales Trend Over Time, Sales by Region, Category Distribution donut, "
             "Top 10 Products, Sales & Profit by Sub-Category."),
            ("Power BI Integration", PURPLE,
             "Power BI Desktop connects to SalesAnalysisDB via SQL Server connector. "
             "Three dashboard pages: Sales Overview, Product Performance, Customer & Market Insights. "
             "Data entered via the Tkinter form flows directly into Power BI reports."),
            ("Tech Stack", RED,
             "Python 3.x  |  Tkinter  |  pyodbc  |  Matplotlib  |  "
             "SQL Server 2019+  |  ODBC Driver 17  |  Power BI Desktop"),
        ]
        for title, clr, body in sections:
            card = tk.Frame(pad, bg="#14143A",
                            highlightbackground=clr, highlightthickness=1)
            card.pack(fill="x", pady=6)
            tk.Frame(card, bg=clr, height=3).pack(fill="x")
            tk.Label(card, text=title, bg="#14143A", fg=clr,
                     font=("Segoe UI",11,"bold"),
                     anchor="w").pack(anchor="w", padx=18, pady=(12,4))
            tk.Frame(card, bg="#2A2A5A", height=1).pack(fill="x", padx=18)
            tk.Label(card, text=body, bg="#14143A", fg="#E5E7EB",
                     font=("Segoe UI",10), justify="left",
                     wraplength=860, anchor="w").pack(anchor="w", padx=18, pady=(8,14))

# ════════════════════════════════════════════════════════════════════════════
# SIGN IN PAGE
# ════════════════════════════════════════════════════════════════════════════
class SignInPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG); self.pack(fill="both", expand=True)
        self.app = app
        outer = tk.Frame(self, bg=BG)
        outer.place(relx=0.5, rely=0.5, anchor="center")
        card = tk.Frame(outer, bg="#14143A",
                        highlightbackground="#7C3AED", highlightthickness=1)
        card.pack(ipadx=4, ipady=4)
        self.body = tk.Frame(card, bg="#14143A")
        self.body.pack(padx=36, pady=28, fill="x")
        self._render("login")

    def _render(self, mode):
        for w in self.body.winfo_children(): w.destroy()
        self.mode = mode
        tk.Label(self.body,
                 text="Welcome back" if mode=="login" else "Create account",
                 bg=BG2, fg=TEXT, font=("Segoe UI",16,"bold")).pack(anchor="w")
        tk.Label(self.body,
                 text="Sign in to continue." if mode=="login" else "Register to get started.",
                 bg=BG2, fg=MUTED, font=("Segoe UI",10)).pack(anchor="w", pady=(2,16))
        self.fields={}
        spec=[]
        if mode=="register": spec.append(("Full Name","name",False))
        spec+=[("Username","username",False),("Password","password",True)]
        if mode=="register": spec.append(("Confirm Password","confirm",True))
        for lbl,key,secret in spec:
            tk.Label(self.body, text=lbl, bg=BG2, fg=MUTED,
                     font=("Segoe UI",9)).pack(anchor="w")
            frm,ent = dark_entry(self.body, show="*" if secret else "")
            frm.pack(fill="x", pady=(2,8))
            self.fields[key]=ent
        self.msg=tk.StringVar()
        tk.Label(self.body, textvariable=self.msg, bg=BG2, fg=RED,
                 font=("Segoe UI",9), wraplength=300).pack(pady=(0,6))
        br = tk.Frame(self.body, bg=BG2); br.pack(fill="x", pady=(2,0))
        dark_btn(br,"Sign In" if mode=="login" else "Create Account",
                 self._action, bg="#7C3AED", padx=20, pady=9).pack(side="left",padx=(0,8))
        other = "Register" if mode=="login" else "Sign In"
        om    = "register" if mode=="login" else "login"
        dark_btn(br, other, lambda m=om: self._render(m),
                 bg="#34D399", fg="#0B0B1F", padx=20, pady=9).pack(side="left")
        self.body.config(width=340)

    def _v(self,k): return self.fields[k].get().strip()

    def _action(self):
        if self.mode=="login": self._login()
        else: self._register()

    def _login(self):
        u,p=self._v("username"),self._v("password")
        if not u or not p: self.msg.set("Fill in all fields."); return
        users=load_users()
        if u not in users: self.msg.set("Username not found."); return
        if users[u]["password"]!=hashpw(p): self.msg.set("Wrong password."); return
        self.app.on_login(u)

    def _register(self):
        n,u,p=self._v("name"),self._v("username"),self._v("password")
        c=self._v("confirm")
        if not all([n,u,p,c]): self.msg.set("Fill in all fields."); return
        if len(u)<3: self.msg.set("Username min 3 chars."); return
        if len(p)<6: self.msg.set("Password min 6 chars."); return
        if p!=c: self.msg.set("Passwords don't match."); return
        users=load_users()
        if u in users: self.msg.set("Username taken."); return
        users[u]={"name":n,"password":hashpw(p)}
        save_users(users)
        messagebox.showinfo("Success",f"Account created! Welcome, {n}.")
        self.app.on_login(u)

# ════════════════════════════════════════════════════════════════════════════
# MAIN PAGE
# ════════════════════════════════════════════════════════════════════════════
class MainPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG); self.pack(fill="both", expand=True)
        self.app=app
        self._all_data=[]; self._filtered=[]; self._sort_col=None; self._sort_asc=True

        # Tab bar
        tabbar = tk.Frame(self, bg="#0F0F2D", height=44)
        tabbar.pack(fill="x"); tabbar.pack_propagate(False)
        tk.Frame(tabbar, bg=BORDER, height=1).pack(side="bottom", fill="x")
        self._tab_btns={}; self._tab_frames={}
        for lbl in ("⊞  Dataset","▪  Dashboard","i  About"):
            b = tk.Button(tabbar, text=lbl, bg="#0F0F2D", fg="#6B7280",
                          font=("Segoe UI",10), relief="flat", cursor="hand2",
                          padx=18, pady=0, bd=0,
                          command=lambda l=lbl: self._switch(l),
                          activebackground="#1E1E4D", activeforeground="#A78BFA")
            b.pack(side="left")
            self._tab_btns[lbl]=b
            f=tk.Frame(self,bg=BG); self._tab_frames[lbl]=f

        self._build_dataset_tab(self._tab_frames["⊞  Dataset"])
        self._build_dash_tab(self._tab_frames["▪  Dashboard"])
        self._build_about_tab(self._tab_frames["i  About"])
        # FIX 1: Always start on Dataset tab
        self._switch("⊞  Dataset")
        self._load_dataset()

    def _switch(self, name):
        for t,f in self._tab_frames.items():
            f.pack_forget()
            self._tab_btns[t].config(bg=BG2, fg=MUTED, font=("Segoe UI",10))
        self._tab_frames[name].pack(fill="both", expand=True)
        self._tab_btns[name].config(bg="#7C3AED", fg="#FFFFFF", font=("Segoe UI",10,"bold"))

    def _build_about_tab(self, parent):
        AboutPage(parent, self.app)

    # ════════════════════════════════════════════════════════════════════════
    # DATASET TAB
    # ════════════════════════════════════════════════════════════════════════
    def _build_dataset_tab(self, parent):
        pane = tk.PanedWindow(parent, orient="horizontal",
                              bg=BG, sashwidth=4, sashrelief="flat")
        pane.pack(fill="both", expand=True)

        # LEFT form panel
        left = tk.Frame(pane, bg=SIDEBAR, width=300)
        pane.add(left, minsize=260)

        lhdr = tk.Frame(left, bg="#7C3AED", height=36)
        lhdr.pack(fill="x"); lhdr.pack_propagate(False)
        tk.Label(lhdr, text="  ◆  ADD NEW RECORD", bg="#7C3AED", fg="white",
                 font=("Segoe UI",9,"bold")).pack(side="left", padx=10, pady=8)

        lcanvas = tk.Canvas(left, bg=SIDEBAR, highlightthickness=0)
        lsb = ttk.Scrollbar(left, orient="vertical", command=lcanvas.yview,
                             style="Dark.Vertical.TScrollbar")
        lcanvas.configure(yscrollcommand=lsb.set)
        lsb.pack(side="right", fill="y"); lcanvas.pack(fill="both", expand=True)
        linner = tk.Frame(lcanvas, bg=SIDEBAR)
        lwin = lcanvas.create_window((0,0), window=linner, anchor="nw")
        lcanvas.bind("<Configure>", lambda e: lcanvas.itemconfig(lwin,width=e.width))
        linner.bind("<Configure>",
                    lambda e: lcanvas.configure(scrollregion=lcanvas.bbox("all")))
        lcanvas.bind("<MouseWheel>",
                     lambda e: lcanvas.yview_scroll(-1*(e.delta//120),"units"))

        self.form_vars={}
        FIELDS=[
            ("Order ID *",        "order_id",       "entry","CA-2024-001"),
            ("Order Date *",      "order_date",     "entry",str(date.today())),
            ("Ship Date *",       "ship_date",      "entry",str(date.today())),
            ("Ship Mode *",       "ship_mode",      "combo",["First Class","Second Class","Standard Class","Same Day"]),
            ("Order Priority",    "order_priority", "combo",["Low","Medium","High","Critical"]),
            ("Customer ID *",     "customer_id",    "entry","CG-12520"),
            ("Customer Name *",   "customer_name",  "entry","Full name"),
            ("Segment *",         "segment",        "combo",["Consumer","Corporate","Home Office"]),
            ("City *",            "city",           "entry","e.g. New York"),
            ("State *",           "state",          "entry","e.g. New York"),
            ("Country *",         "country",        "entry","e.g. United States"),
            ("Region *",          "region",         "combo",["East","West","Central","South"]),
            ("Product Name *",    "product_name",   "entry","Full product name"),
            ("Category *",        "category",       "combo",["Furniture","Office Supplies","Technology"]),
            ("Sub-Category *",    "sub_category",   "entry","e.g. Chairs"),
            ("Sales ($) *",       "sales",          "entry","0.00"),
            ("Quantity *",        "quantity",       "entry","1"),
            ("Discount (0-1)",    "discount",       "entry","0.00"),
            ("Profit ($)",        "profit",         "entry","0.00"),
            ("Shipping Cost ($)", "shipping_cost",  "entry","0.00"),
        ]
        pad=tk.Frame(linner,bg=SIDEBAR); pad.pack(fill="x",padx=12,pady=4)
        for lbl,key,wtype,opts in FIELDS:
            tk.Label(pad,text=lbl,bg=SIDEBAR,fg=MUTED,
                     font=("Segoe UI",9)).pack(anchor="w",pady=(6,1))
            if wtype=="entry":
                frm,ent=dark_entry(pad,placeholder=opts)
                frm.pack(fill="x"); self.form_vars[key]=ent
            else:
                var=tk.StringVar()
                cb=ttk.Combobox(pad,textvariable=var,values=opts,
                                state="readonly",font=("Segoe UI",10),
                                style="Dark.TCombobox")
                cb.current(0); cb.pack(fill="x")
                self.form_vars[key]=var

        self.form_status=tk.StringVar()
        tk.Label(pad,textvariable=self.form_status,bg=SIDEBAR,fg=GREEN,
                 font=("Segoe UI",9),wraplength=240).pack(pady=(8,4))
        br2=tk.Frame(pad,bg=SIDEBAR); br2.pack(fill="x",pady=(0,4))
        dark_btn(br2,"Submit Record",self._submit,
                 bg="#7C3AED",padx=12,pady=8).pack(side="left",padx=(0,6))
        dark_btn(br2,"Clear",self._clear_form,
                 bg="#1E1E4D",padx=12,pady=8).pack(side="left")

        # RIGHT table panel
        right=tk.Frame(pane,bg=BG); pane.add(right,minsize=600)
        thead=tk.Frame(right,bg=BG); thead.pack(fill="x",padx=10,pady=(10,4))
        lh=tk.Frame(thead,bg=BG); lh.pack(side="left")
        tk.Label(lh,text="⊞  Global Superstore Dataset",bg=BG,fg=TEXT,
                 font=("Segoe UI",12,"bold")).pack(side="left")
        self.row_count_var=tk.StringVar(value="Loading...")
        tk.Label(lh,textvariable=self.row_count_var,bg=BG,fg=MUTED,
                 font=("Segoe UI",9)).pack(side="left",padx=10)

        sf=tk.Frame(thead,bg=BG3,
                    highlightbackground=BORDER,highlightthickness=1)
        sf.pack(side="right")
        self.search_var=tk.StringVar()
        srch=tk.Entry(sf,textvariable=self.search_var,bg=BG3,fg=MUTED,
                      font=("Segoe UI",10),relief="flat",bd=0,
                      width=22,insertbackground=TEXT)
        srch.insert(0,"Search...")
        srch.pack(padx=8,pady=6)
        srch.bind("<FocusIn>",  lambda e:(srch.delete(0,"end"),srch.config(fg=TEXT)) if "Search" in srch.get() else None)
        srch.bind("<FocusOut>", lambda e:(srch.insert(0,"Search..."),srch.config(fg=MUTED)) if not srch.get() else None)
        self.search_var.trace("w", lambda *a: self._apply_search())

        tbl=tk.Frame(right,bg=BG); tbl.pack(fill="both",expand=True,padx=8,pady=(0,8))
        COLS=("#","Order ID","Order Date","Ship Date","Ship Mode",
              "Customer ID","Customer Name","Segment","City","State",
              "Country","Region","Category","Sub-Category","Product Name",
              "Sales","Qty","Discount","Profit","Ship Cost","Priority")
        self.tree=ttk.Treeview(tbl,columns=COLS,show="headings",
                               style="Dark.Treeview",selectmode="browse")
        CW={"#":50,"Order ID":90,"Order Date":82,"Ship Date":82,
            "Ship Mode":95,"Customer ID":80,"Customer Name":120,
            "Segment":78,"City":80,"State":78,"Country":80,"Region":62,
            "Category":90,"Sub-Category":86,"Product Name":160,
            "Sales":66,"Qty":44,"Discount":62,"Profit":66,
            "Ship Cost":80,"Priority":80}
        for col in COLS:
            self.tree.heading(col,text=col,command=lambda c=col:self._sort(c))
            self.tree.column(col,width=CW.get(col,80),minwidth=36,stretch=False)
        self.tree.tag_configure("odd",  background=ROW_ODD)
        self.tree.tag_configure("even", background=ROW_EVEN)
        self.tree.tag_configure("new",  background="#1F3A1F",foreground="#3FB950")
        vsb=ttk.Scrollbar(tbl,orient="vertical",command=self.tree.yview,
                          style="Dark.Vertical.TScrollbar")
        hsb=ttk.Scrollbar(tbl,orient="horizontal",command=self.tree.xview,
                          style="Dark.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set,xscrollcommand=hsb.set)
        self.tree.grid(row=0,column=0,sticky="nsew")
        vsb.grid(row=0,column=1,sticky="ns")
        hsb.grid(row=1,column=0,sticky="ew")
        tbl.rowconfigure(0,weight=1); tbl.columnconfigure(0,weight=1)
        self.tree.bind("<ButtonRelease-1>",self._on_row_click)

    # ── FIX 2: Dataset load ───────────────────────────────────────────────────
    def _load_dataset(self):
        self.row_count_var.set("Loading dataset...")
        def fetch():
            try:
                conn=get_conn(); cur=conn.cursor()
                # Simple direct query — no UNION to avoid failures
                cur.execute(
                    "SELECT [Row ID],[Order ID],"
                    "CONVERT(NVARCHAR,[Order Date],103),"
                    "CONVERT(NVARCHAR,[Ship Date],103),"
                    "[Ship Mode],[Customer ID],[Customer Name],[Segment],"
                    "[City],[State],[Country],[Region],[Category],[Sub-Category],"
                    "[Product Name],[Sales],[Quantity],[Discount],[Profit],"
                    "[Shipping Cost],[Order Priority] "
                    "FROM dbo.Global_Superstore2")
                rows=list(cur.fetchall())
                # Try to append SalesData
                try:
                    cur.execute(
                        "SELECT CAST(51291+ID AS NVARCHAR),"
                        "ISNULL(OrderID,''),"
                        "ISNULL(CONVERT(NVARCHAR,OrderDate,103),''),"
                        "ISNULL(CONVERT(NVARCHAR,ShipDate,103),''),"
                        "ISNULL(ShipMode,''),ISNULL(CustomerID,''),"
                        "ISNULL(CustomerName,''),ISNULL(Segment,''),"
                        "ISNULL(City,''),ISNULL(State,''),ISNULL(Country,''),"
                        "ISNULL(Region,''),ISNULL(Category,''),"
                        "ISNULL(SubCategory,''),ISNULL(ProductName,''),"
                        "ISNULL(CAST(Sales AS NVARCHAR),''),"
                        "ISNULL(CAST(Quantity AS NVARCHAR),''),"
                        "ISNULL(CAST(Discount AS NVARCHAR),''),"
                        "ISNULL(CAST(Profit AS NVARCHAR),''),"
                        "ISNULL(CAST(ShippingCost AS NVARCHAR),''),"
                        "ISNULL(OrderPriority,'') "
                        "FROM dbo.SalesData ORDER BY ID")
                    rows+=list(cur.fetchall())
                except: pass
                conn.close()
                self.after(0,lambda: self._populate_table(rows))
            except Exception as ex:
                self.after(0,lambda: self.row_count_var.set(f"DB Error: {ex}"))
        threading.Thread(target=fetch,daemon=True).start()

    def _populate_table(self,rows):
        self._all_data=[tuple("" if v is None else str(v) for v in r) for r in rows]
        self._filtered=list(self._all_data)
        self._refresh_table()

    def _refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        for i,row in enumerate(self._filtered):
            tag="even" if i%2==0 else "odd"
            self.tree.insert("","end",values=row,tags=(tag,))
        t=len(self._all_data); s=len(self._filtered)
        self.row_count_var.set(f"{s:,} records" if s==t else f"{s:,} of {t:,} records")

    def _apply_search(self):
        q=self.search_var.get().strip().lower()
        if not q or q=="search...":
            self._filtered=list(self._all_data)
        else:
            self._filtered=[r for r in self._all_data if any(q in v.lower() for v in r)]
        self._refresh_table()

    def _sort(self,col):
        COLS=("#","Order ID","Order Date","Ship Date","Ship Mode",
              "Customer ID","Customer Name","Segment","City","State",
              "Country","Region","Category","Sub-Category","Product Name",
              "Sales","Qty","Discount","Profit","Ship Cost","Priority")
        idx=COLS.index(col)
        self._sort_asc=not self._sort_asc if self._sort_col==col else True
        self._sort_col=col
        try: self._filtered.sort(key=lambda r:float(r[idx]) if r[idx] else 0,reverse=not self._sort_asc)
        except: self._filtered.sort(key=lambda r:r[idx].lower(),reverse=not self._sort_asc)
        self._refresh_table()

    def _on_row_click(self,event):
        sel=self.tree.selection()
        if not sel: return
        vals=self.tree.item(sel[0],"values")
        mapping={"order_id":1,"order_date":2,"ship_date":3,"ship_mode":4,
                 "customer_id":5,"customer_name":6,"segment":7,"city":8,
                 "state":9,"country":10,"region":11,"category":12,
                 "sub_category":13,"product_name":14,"sales":15,"quantity":16,
                 "discount":17,"profit":18,"shipping_cost":19,"order_priority":20}
        for key,idx in mapping.items():
            w=self.form_vars[key]; v=vals[idx] if idx<len(vals) else ""
            if isinstance(w,tk.StringVar):
                try: w.set(v)
                except: pass
            else: w.delete(0,"end"); w.insert(0,v); w.config(fg=TEXT)

    def _getv(self,key):
        w=self.form_vars[key]
        if isinstance(w,tk.StringVar): return w.get().strip()
        v=w.get(); ph=getattr(w,"_ph","")
        return "" if v==ph else v.strip()

    REQUIRED=["order_id","order_date","ship_date","ship_mode","customer_id",
              "customer_name","segment","city","state","country","region",
              "product_name","category","sub_category","sales","quantity"]

    def _submit(self):

        missing = [
            k.replace("_", " ").title()
            for k in self.REQUIRED
            if not self._getv(k)
        ]

        if missing:
            messagebox.showwarning(
                "Missing Fields",
                "Please fill in:\n\n" + "\n".join(missing)
            )
            return

        order_id = self._getv("order_id")
        order_date = self._getv("order_date")
        ship_date = self._getv("ship_date")

        customer_id = self._getv("customer_id")
        customer_name = self._getv("customer_name")

        city = self._getv("city")
        state = self._getv("state")
        country = self._getv("country")

        product_name = self._getv("product_name")

        sales = self._getv("sales")
        quantity = self._getv("quantity")
        discount = self._getv("discount")
        profit = self._getv("profit")
        shipping_cost = self._getv("shipping_cost")

        # --------------------------------
        # ORDER ID
        # Example: CA-2024-001
        # --------------------------------

        if not re.fullmatch(r"[A-Z]{2}-\d{4}-\d{3}", order_id):
            messagebox.showerror(
                "Validation Error",
                "Order ID must be like:\nCA-2024-001"
            )
            return

        # --------------------------------
        # CUSTOMER ID
        # Example: CG-12520
        # --------------------------------

        if not re.fullmatch(r"[A-Z]{2}-\d{5}", customer_id):
            messagebox.showerror(
                "Validation Error",
                "Customer ID must be like:\nCG-12520"
            )
            return

        # --------------------------------
        # CUSTOMER NAME
        # --------------------------------

        if not re.fullmatch(r"[A-Za-z ]{3,50}", customer_name):
            messagebox.showerror(
                "Validation Error",
                "Customer Name must contain letters only."
            )
            return

        # --------------------------------
        # CITY
        # --------------------------------

        if not re.fullmatch(r"[A-Za-z ]{2,50}", city):
            messagebox.showerror(
                "Validation Error",
                "City must contain letters only."
            )
            return

        # --------------------------------
        # STATE
        # --------------------------------

        if not re.fullmatch(r"[A-Za-z ]{2,50}", state):
            messagebox.showerror(
                "Validation Error",
                "State must contain letters only."
            )
            return

        # --------------------------------
        # COUNTRY
        # --------------------------------

        if not re.fullmatch(r"[A-Za-z ]{2,50}", country):
            messagebox.showerror(
                "Validation Error",
                "Country must contain letters only."
            )
            return

        # --------------------------------
        # PRODUCT NAME
        # --------------------------------

        if len(product_name) < 3:
            messagebox.showerror(
                "Validation Error",
                "Enter valid Product Name."
            )
            return

        # --------------------------------
        # DATE VALIDATION
        # --------------------------------

        try:
            od = datetime.strptime(order_date, "%Y-%m-%d")
            sd = datetime.strptime(ship_date, "%Y-%m-%d")

            if sd < od:
                messagebox.showerror(
                    "Validation Error",
                    "Ship Date cannot be before Order Date."
                )
                return

        except:
            messagebox.showerror(
                "Validation Error",
                "Date format must be YYYY-MM-DD"
            )
            return

        # --------------------------------
        # SALES
        # --------------------------------

        try:
            sales = float(sales)

            if sales <= 0:
                raise ValueError

        except:
            messagebox.showerror(
                "Validation Error",
                "Sales must be greater than 0."
            )
            return

        # --------------------------------
        # QUANTITY
        # --------------------------------

        try:
            quantity = int(quantity)

            if quantity < 1 or quantity > 10000:
                raise ValueError

        except:
            messagebox.showerror(
                "Validation Error",
                "Quantity must be between 1 and 10000."
            )
            return

        # --------------------------------
        # DISCOUNT
        # --------------------------------

        try:
            discount = float(discount)

            if discount < 0 or discount > 1:
                raise ValueError

        except:
            messagebox.showerror(
                "Validation Error",
                "Discount must be between 0 and 1."
            )
            return

        # --------------------------------
        # PROFIT
        # --------------------------------

        try:
            profit = float(profit)

        except:
            messagebox.showerror(
                "Validation Error",
                "Profit must be numeric."
            )
            return

        # --------------------------------
        # SHIPPING COST
        # --------------------------------

        try:
            shipping_cost = float(shipping_cost)

            if shipping_cost < 0:
                raise ValueError

        except:
            messagebox.showerror(
                "Validation Error",
                "Shipping Cost cannot be negative."
            )
            return

        values = [
            order_id,
            order_date,
            ship_date,
            self._getv("ship_mode"),
            customer_id,
            customer_name,
            self._getv("segment"),
            city,
            state,
            country,
            self._getv("region"),
            product_name,
            self._getv("category"),
            self._getv("sub_category"),
            sales,
            quantity,
            discount,
            profit,
            shipping_cost,
            self._getv("order_priority"),
        ]

        self.form_status.set("Saving...")
        self.update_idletasks()

        def do():
            try:
                conn = get_conn()
                conn.execute(INSERT_SALES, values)
                conn.commit()
                conn.close()

                self.after(0, self._on_save_ok)

            except Exception as ex:
                self.after(
                    0,
                    lambda: self._on_save_err(str(ex))
                )

        threading.Thread(
            target=do,
            daemon=True
        ).start()

    def _on_save_ok(self):
        self.form_status.set("✔  Record saved!")
        messagebox.showinfo("Saved","Record inserted into SQL Server.")
        self._clear_form(); self._append_new_row()

    def _append_new_row(self):
        def fetch():
            try:
                conn=get_conn(); cur=conn.cursor()
                cur.execute(
                    "SELECT TOP 1 CAST(51291+ID AS NVARCHAR),"
                    "ISNULL(OrderID,''),ISNULL(CONVERT(NVARCHAR,OrderDate,103),''),"
                    "ISNULL(CONVERT(NVARCHAR,ShipDate,103),''),ISNULL(ShipMode,''),"
                    "ISNULL(CustomerID,''),ISNULL(CustomerName,''),ISNULL(Segment,''),"
                    "ISNULL(City,''),ISNULL(State,''),ISNULL(Country,''),ISNULL(Region,''),"
                    "ISNULL(Category,''),ISNULL(SubCategory,''),ISNULL(ProductName,''),"
                    "ISNULL(CAST(Sales AS NVARCHAR),''),ISNULL(CAST(Quantity AS NVARCHAR),''),"
                    "ISNULL(CAST(Discount AS NVARCHAR),''),ISNULL(CAST(Profit AS NVARCHAR),''),"
                    "ISNULL(CAST(ShippingCost AS NVARCHAR),''),ISNULL(OrderPriority,'') "
                    "FROM dbo.SalesData ORDER BY ID DESC")
                row=cur.fetchone(); conn.close()
                if row: self.after(0,lambda: self._add_row(row))
            except: self.after(0,self._load_dataset)
        threading.Thread(target=fetch,daemon=True).start()

    def _add_row(self,row):
        nr=tuple("" if v is None else str(v) for v in row)
        self._all_data.append(nr); self._filtered.append(nr)
        item=self.tree.insert("","end",values=nr,tags=("new",))
        self.tree.see(item); self.tree.selection_set(item)
        self.row_count_var.set(f"{len(self._filtered):,} records")

    def _on_save_err(self,msg):
        self.form_status.set("⚠  SQL unavailable")
        messagebox.showwarning("Error",f"Could not save to SQL Server.\n\n{msg}")

    def _clear_form(self):
        for key,w in self.form_vars.items():
            if isinstance(w,tk.StringVar): w.set("")
            else:
                ph=getattr(w,"_ph",""); w.delete(0,"end")
                if ph: w.insert(0,ph); w.config(fg=MUTED)
        self.form_status.set("")

    # ════════════════════════════════════════════════════════════════════════
    # DASHBOARD TAB — Power BI style
    # ════════════════════════════════════════════════════════════════════════
    def _build_dash_tab(self, parent):
        if not MPL_AVAILABLE:
            tk.Label(parent, text="pip install matplotlib",
                     bg=BG, fg=MUTED, font=("Segoe UI",13)
                     ).place(relx=0.5,rely=0.5,anchor="center")
            return

        # FIX 4: Filter bar with visible text
        fbar=tk.Frame(parent,bg=BG2,height=46)
        fbar.pack(fill="x"); fbar.pack_propagate(False)
        tk.Frame(fbar,bg=BORDER,height=1).pack(side="bottom",fill="x")
        tk.Label(fbar,text="  ◆  Interactive Dashboard",
                 bg=BG2,fg="#A78BFA",font=("Segoe UI",11,"bold")).pack(side="left",padx=4)

        frow=tk.Frame(fbar,bg=BG2); frow.pack(side="right",padx=12)
        self.filter_year   = tk.StringVar(value="All Years")
        self.filter_region = tk.StringVar(value="All Regions")
        self.filter_cat    = tk.StringVar(value="All Categories")

        for lbl,var,vals in [
            ("Year:",   self.filter_year,   ["All Years","2011","2012","2013","2014"]),
            ("Region:", self.filter_region, ["All Regions","Central","North","South","East","West","APAC","EMEA","Africa","Canada","Caribbean","North Asia","Oceania","Southeast Asia","Central Asia"]),
            ("Category:",self.filter_cat,   ["All Categories","Furniture","Office Supplies","Technology"]),
        ]:
            tk.Label(frow,text=lbl,bg=BG2,fg=TEXT,
                     font=("Segoe UI",9)).pack(side="left",padx=(10,3))
            cb=ttk.Combobox(frow,textvariable=var,values=vals,
                            state="readonly",font=("Segoe UI",9),
                            style="Dark.TCombobox",width=13)
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>",lambda e:self._load_charts())
        dark_btn(frow,"↻ Refresh",self._load_charts,
                 bg=ACCENT,padx=10,pady=4).pack(side="left",padx=(12,0))

        # KPI row — Power BI style dark cards
        kpi_row=tk.Frame(parent,bg=BG); kpi_row.pack(fill="x",padx=14,pady=(10,6))
        self.kpi_vars={}
        kpi_specs = [
            ("Total Sales",    "kpi_sales",  "#22D3EE"),
            ("Total Profit",   "kpi_profit", "#34D399"),
            ("Total Orders",   "kpi_orders", "#A78BFA"),
            ("Total Quantity", "kpi_qty",    "#FBBF24"),
        ]
        for lbl,key,clr in kpi_specs:
            card=tk.Frame(kpi_row, bg="#14143A",
                          highlightbackground=clr, highlightthickness=1)
            card.pack(side="left",fill="x",expand=True,padx=5,ipady=6)
            tk.Frame(card, bg=clr, height=3).pack(fill="x")
            tk.Label(card,text=lbl,bg="#14143A",fg="#6B7280",
                     font=("Segoe UI",9,"bold")).pack(pady=(10,2))
            var=tk.StringVar(value="--")
            tk.Label(card,textvariable=var,bg="#14143A",fg=clr,
                     font=("Segoe UI",18,"bold")).pack(pady=(0,12))
            self.kpi_vars[key]=var

        # Live label
        live_row=tk.Frame(parent,bg=BG); live_row.pack(fill="x",padx=14,pady=(0,4))
        self.live_lbl=tk.Label(live_row,text="Live · loading...",
                                bg=BG,fg=MUTED,font=("Segoe UI",9))
        self.live_lbl.pack(side="left")

        self.chart_frame=tk.Frame(parent,bg=BG)
        self.chart_frame.pack(fill="both",expand=True,padx=14,pady=(0,8))
        self._load_charts()

    def _load_charts(self):
        if not MPL_AVAILABLE: return
        yr  = self.filter_year.get()
        reg = self.filter_region.get()
        cat = self.filter_cat.get()
        parts=[]
        if yr !="All Years":      parts.append(f"(LEFT([Order Date],4)='{yr}' OR RIGHT([Order Date],4)='{yr}')")
        if reg!="All Regions":    parts.append(f"[Region]='{reg}'")
        if cat!="All Categories": parts.append(f"[Category]='{cat}'")
        where=("WHERE "+" AND ".join(parts)) if parts else ""

        def fetch():
            try:
                conn=get_conn(); cur=conn.cursor()
                # KPIs
                cur.execute(f"SELECT SUM(CAST([Sales] AS FLOAT)),SUM(CAST([Profit] AS FLOAT)),COUNT(*),SUM(CAST([Quantity] AS INT)) FROM dbo.Global_Superstore2 {where}")
                kpi=cur.fetchone()
                # Sales trend by year — use LEFT(text,4) since Order Date stored as text
                # Try to extract year from text date field safely
                cur.execute(f"""
                    SELECT
                        CASE
                            WHEN [Order Date] LIKE '[0-9][0-9][0-9][0-9]-%' THEN LEFT([Order Date],4)
                            WHEN [Order Date] LIKE '__-__-[0-9][0-9][0-9][0-9]' THEN RIGHT([Order Date],4)
                            ELSE LEFT([Order Date],4)
                        END AS YR,
                        SUM(CAST([Sales] AS FLOAT))
                    FROM dbo.Global_Superstore2 {where}
                    GROUP BY
                        CASE
                            WHEN [Order Date] LIKE '[0-9][0-9][0-9][0-9]-%' THEN LEFT([Order Date],4)
                            WHEN [Order Date] LIKE '__-__-[0-9][0-9][0-9][0-9]' THEN RIGHT([Order Date],4)
                            ELSE LEFT([Order Date],4)
                        END
                    ORDER BY YR
                """)
                trend=cur.fetchall()
                # Sales by Region
                cur.execute(f"SELECT [Region],SUM(CAST([Sales] AS FLOAT)) FROM dbo.Global_Superstore2 {where} GROUP BY [Region] ORDER BY 2 DESC")
                reg_data=cur.fetchall()
                # Category distribution
                cur.execute(f"SELECT [Category],SUM(CAST([Sales] AS FLOAT)) FROM dbo.Global_Superstore2 {where} GROUP BY [Category] ORDER BY 2 DESC")
                cat_data=cur.fetchall()
                # Top 7 Products
                cur.execute(f"SELECT TOP 7 [Product Name],SUM(CAST([Sales] AS FLOAT)) FROM dbo.Global_Superstore2 {where} GROUP BY [Product Name] ORDER BY 2 DESC")
                top_prod=cur.fetchall()
                # Sales by Sub-Category
                cur.execute(f"SELECT [Sub-Category],SUM(CAST([Sales] AS FLOAT)) FROM dbo.Global_Superstore2 {where} GROUP BY [Sub-Category] ORDER BY 2 DESC")
                subcat=cur.fetchall()[:10]
                conn.close()
                self.after(0,lambda: self._draw_charts(kpi,trend,reg_data,cat_data,top_prod,subcat))
            except Exception as ex:
                self.after(0,lambda: self._chart_err(str(ex)))
        threading.Thread(target=fetch,daemon=True).start()

    def _chart_err(self,msg):
        for w in self.chart_frame.winfo_children(): w.destroy()
        tk.Label(self.chart_frame,text=f"Could not load:\n{msg}",
                 bg=BG,fg=RED,font=("Segoe UI",11)).place(relx=.5,rely=.5,anchor="center")

    # FIX 3: Power BI style dashboard
    def _draw_charts(self,kpi,trend,reg_data,cat_data,top_prod,subcat):
        # KPIs
        if kpi and kpi[0] is not None:
            def fmt(v):
                if v is None: return "--"
                if   v>=1e6: return f"{v/1e6:.2f}M"
                elif v>=1e3: return f"{v/1e3:.1f}K"
                return f"{v:.0f}"
            self.kpi_vars["kpi_sales"].set(fmt(kpi[0]))
            self.kpi_vars["kpi_profit"].set(fmt(kpi[1]))
            self.kpi_vars["kpi_orders"].set(fmt(kpi[2]))
            self.kpi_vars["kpi_qty"].set(fmt(kpi[3]))
            self.live_lbl.config(text=f"Live · {kpi[2]:,} records",fg=GREEN)

        for w in self.chart_frame.winfo_children(): w.destroy()

        # Midnight Purple chart theme
        FIG_BG = "#0B0B1F"
        AX_BG  = "#14143A"
        GRD    = "#2A2A5A"
        TC     = "#E5E7EB"
        AC     = "#9CA3AF"
        LINE_C = "#22D3EE"
        BAR_C  = "#7C3AED"
        CAT_COLORS = ["#7C3AED","#22D3EE","#34D399"]

        matplotlib.rcParams.update({
            "font.family":"Segoe UI","axes.titlesize":10,"axes.titleweight":"bold",
            "axes.titlecolor":TC,"axes.labelsize":8,"axes.labelcolor":AC,
            "xtick.labelsize":7.5,"ytick.labelsize":7.5,
            "xtick.color":AC,"ytick.color":AC,
            "axes.spines.top":False,"axes.spines.right":False,
            "axes.spines.left":False,"axes.spines.bottom":False,
            "axes.grid":True,"grid.color":GRD,"grid.linewidth":0.7,
            "grid.linestyle":"--","grid.alpha":1.0,
        })

        fig=Figure(figsize=(14,8.5),facecolor=FIG_BG)
        fig.subplots_adjust(hspace=0.5,wspace=0.3,
                            left=0.04,right=0.98,top=0.95,bottom=0.08)

        def mfmt(x,p):
            if   x>=1e6: return f"{x/1e6:.1f}M"
            elif x>=1e3: return f"{x/1e3:.0f}K"
            return f"{x:.0f}"

        def setup(ax,title,xlabel="",ylabel=""):
            ax.set_facecolor(AX_BG)
            ax.set_title(title,pad=8,color=TC,fontsize=10,fontweight="bold")
            if xlabel: ax.set_xlabel(xlabel,color=AC,fontsize=8)
            if ylabel: ax.set_ylabel(ylabel,color=AC,fontsize=8)
            ax.tick_params(colors=AC,length=0)
            for sp in ax.spines.values(): sp.set_visible(False)

        # 1. Sales Trend Over Time (top wide)
        ax1=fig.add_subplot(3,2,(1,2))
        setup(ax1,"Sales Trend Over Time","","Total Sales")
        if trend:
            yrs=[str(r[0]) for r in trend]; sv=[r[1] for r in trend]
            ax1.plot(yrs,sv,color="#22D3EE",linewidth=2.5,marker="o",
                     markersize=6,markerfacecolor="#7C3AED",
                     markeredgecolor="#22D3EE",markeredgewidth=1.5)
            ax1.fill_between(range(len(yrs)),sv,alpha=0.12,color="#7C3AED")
            ax1.set_xticks(range(len(yrs))); ax1.set_xticklabels(yrs,color=AC)
            ax1.yaxis.set_major_formatter(mticker.FuncFormatter(mfmt))
            ax1.grid(axis="y",color=GRD,linestyle="--")
            ax1.grid(axis="x",visible=False)
            for i,(yr,val) in enumerate(zip(yrs,sv)):
                ax1.annotate(f"{val/1e6:.2f}M",(i,val),
                             textcoords="offset points",xytext=(0,8),
                             ha="center",fontsize=7.5,color=TC,fontweight="bold")

        # 2. Sales by Region (horizontal bar)
        ax2=fig.add_subplot(3,2,3)
        setup(ax2,"Sales by Region","Total Sales","Region")
        if reg_data:
            regs=[r[0] for r in reg_data]; rv=[r[1] for r in reg_data]
            bars=ax2.barh(regs,rv,color=BAR_C,height=0.55,edgecolor="none")
            ax2.xaxis.set_major_formatter(mticker.FuncFormatter(mfmt))
            ax2.grid(axis="x",color=GRD,linestyle="--")
            ax2.grid(axis="y",visible=False)
            ax2.set_xlim(0,max(rv)*1.18)
            for bar,val in zip(bars,rv):
                ax2.text(bar.get_width()+max(rv)*0.01,
                         bar.get_y()+bar.get_height()/2,
                         f"{val/1e6:.1f}M",va="center",
                         fontsize=7.5,color=TC,fontweight="bold")

        # 3. Category Distribution (donut)
        ax3=fig.add_subplot(3,2,4)
        setup(ax3,"Category Sales Distribution")
        if cat_data:
            cats=[r[0] for r in cat_data]; cv=[r[1] for r in cat_data]
            tot=sum(cv)
            wedges,_,auts=ax3.pie(
                cv,labels=None,autopct="%1.1f%%",
                colors=CAT_COLORS[:len(cats)],startangle=90,
                pctdistance=0.78,
                wedgeprops=dict(width=0.55,edgecolor=FIG_BG,linewidth=2))
            for at in auts:
                at.set_fontsize(8); at.set_color(TC); at.set_fontweight("bold")
            patches=[mpatches.Patch(color=CAT_COLORS[i],
                     label=f"{cats[i]}  {cv[i]/tot*100:.1f}%")
                     for i in range(len(cats))]
            ax3.legend(handles=patches,loc="lower center",
                       bbox_to_anchor=(0.5,-0.18),fontsize=7.5,
                       ncol=1,frameon=False,labelcolor=TC)
            ax3.text(0,0,f"${tot/1e6:.1f}M",ha="center",va="center",
                     fontsize=9,fontweight="bold",color=TC)

        # 4. Top Products (horizontal bar)
        ax4=fig.add_subplot(3,2,5)
        setup(ax4,"Top 7 Products by Sales","Total Sales")
        if top_prod:
            # Truncate long names
            prods=[r[0][:28]+"…" if len(r[0])>28 else r[0] for r in top_prod]
            pv=[r[1] for r in top_prod]
            bars4=ax4.barh(prods,pv,color=BAR_C,height=0.5,edgecolor="none")
            ax4.xaxis.set_major_formatter(mticker.FuncFormatter(mfmt))
            ax4.grid(axis="x",color=GRD,linestyle="--")
            ax4.grid(axis="y",visible=False)
            ax4.set_xlim(0,max(pv)*1.2)
            ax4.tick_params(axis="y",labelsize=7,colors=AC)
            for bar,val in zip(bars4,pv):
                ax4.text(bar.get_width()+max(pv)*0.01,
                         bar.get_y()+bar.get_height()/2,
                         f"{val/1e3:.0f}K",va="center",
                         fontsize=7.5,color=TC,fontweight="bold")

        # 5. Sales by Sub-Category
        ax5=fig.add_subplot(3,2,6)
        setup(ax5,"Sales by Sub-Category","Total Sales")
        if subcat:
            sn=[r[0] for r in subcat]; sv5=[r[1] for r in subcat]
            bars5=ax5.barh(sn,sv5,color=BAR_C,height=0.5,edgecolor="none")
            ax5.xaxis.set_major_formatter(mticker.FuncFormatter(mfmt))
            ax5.grid(axis="x",color=GRD,linestyle="--")
            ax5.grid(axis="y",visible=False)
            ax5.set_xlim(0,max(sv5)*1.2)
            ax5.tick_params(axis="y",labelsize=7.5,colors=AC)
            for bar,val in zip(bars5,sv5):
                ax5.text(bar.get_width()+max(sv5)*0.01,
                         bar.get_y()+bar.get_height()/2,
                         f"{val/1e6:.2f}M",va="center",
                         fontsize=7.5,color=TC,fontweight="bold")

        canvas=FigureCanvasTkAgg(fig,master=self.chart_frame)
        canvas.draw(); canvas.get_tk_widget().pack(fill="both",expand=True)


# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    App().mainloop()
