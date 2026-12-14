"""
gui.py - Cafeteria Ordering System interface.
Only implemented features are shown:
Client: Menu, Cart, My Orders.
Vendor: Orders and My Menu.
"""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from pathlib import Path


class BaseScreen(tk.Frame):
    ORANGE = "#F15A24"
    ORANGE_DARK = "#D94716"
    DARK = "#2D211D"
    MUTED = "#897A72"
    BG = "#FFF7F1"
    WHITE = "#FFFFFF"
    LINE = "#F0E2D8"
    PALE = "#FFF0E6"
    GREEN = "#25845A"

    def __init__(self, app, user=None):
        super().__init__(app, bg=self.BG)
        self.app, self.db, self.user = app, app.db, user
        self.build()

    def build(self):
        raise NotImplementedError

    def add_doodle_background(self, parent):
        """Place the soft gray gradient and cafeteria sketch behind a screen."""
        asset = Path(__file__).parent / "cafeteria_doodle_bg.png"
        try:
            image = tk.PhotoImage(file=str(asset))
        except tk.TclError:
            return None

        canvas = tk.Canvas(parent, highlightthickness=0, bd=0, bg="#F0F2F4")
        canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        image_id = canvas.create_image(0, 0, image=image, anchor="nw")
        parent._doodle_background_image = image
        parent._doodle_background_canvas = canvas

        def keep_background(event=None):
            if canvas.winfo_exists():
                canvas.coords(image_id, max(0, (canvas.winfo_width() - image.width()) // 2),
                              max(0, (canvas.winfo_height() - image.height()) // 2))

        canvas.bind("<Configure>", keep_background)
        canvas.lower()
        return canvas

    def button(self, parent, text, command, primary=False, compact=False):
        bg = self.ORANGE if primary else "#FFF0E7"
        fg = "#FFFFFF" if primary else self.ORANGE_DARK
        btn = tk.Button(
            parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=self.ORANGE_DARK if primary else "#FFE1D0",
            activeforeground="white" if primary else self.ORANGE_DARK,
            relief="flat", bd=0, cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=13 if compact else 18, pady=7 if compact else 10
        )
        normal_bg = bg
        hover_bg = self.ORANGE_DARK if primary else "#FFE1D0"
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover_bg))
        btn.bind("<Leave>", lambda e: btn.configure(bg=normal_bg))
        return btn

    def make_table(self, parent, columns, height=12):
        table = ttk.Treeview(parent, columns=list(columns), show="headings", height=height)
        for key, (heading, width) in columns.items():
            table.heading(key, text=heading)
            table.column(key, width=width, anchor="w")
        return table

    @staticmethod
    def clear(table):
        table.delete(*table.get_children())

    def selected(self, table):
        selection = table.selection()
        if not selection:
            messagebox.showwarning("Select a row", "Please select an item first.")
            return None
        return int(selection[0])

    def page_heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, bg=self.BG, fg=self.DARK,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(parent, text=subtitle, bg=self.BG, fg=self.MUTED,
                     font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 13))


class LoginScreen(BaseScreen):
    def build(self):
        # Orange gradient background, drawn on a Canvas so it resizes with the window.
        self.configure(bg="#FF6A24")
        self.background = tk.Canvas(self, highlightthickness=0, bd=0)
        self.background.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.background.bind("<Configure>", self._draw_background)

        # Main login card.
        panel = tk.Frame(
            self, bg="#FFFCF8", padx=42, pady=32,
            highlightthickness=1, highlightbackground="#FFE0CC"
        )
        panel.place(relx=.5, rely=.5, anchor="center")

        # Brand header.
        brand = tk.Frame(panel, bg="#FFFCF8")
        brand.pack(fill="x", pady=(0, 24))

        logo = tk.Label(
            brand, text="✦", bg="#F4511E", fg="#FFFFFF",
            font=("Segoe UI Symbol", 23, "bold"), width=2, height=1
        )
        logo.pack(side="left", ipady=3)

        tk.Frame(brand, bg="#F4511E", width=2, height=48).pack(
            side="left", padx=14
        )
        tk.Label(
            brand, text="CAFETERIA\nORDER SYSTEM", bg="#FFFCF8",
            fg=self.DARK, justify="left",
            font=("Segoe UI", 12, "bold")
        ).pack(side="left")

        tk.Label(
            panel, text="Welcome back!", bg="#FFFCF8", fg="#321A12",
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w")
        tk.Label(
            panel, text="Log in to continue to your account.",
            bg="#FFFCF8", fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(4, 20))

        # Client/Vendor selector with clear visual icons.
        self.role = tk.StringVar(value="client")
        roles = tk.Frame(
            panel, bg="#FFF0E6", padx=4, pady=4,
            highlightthickness=1, highlightbackground="#FFD7C1"
        )
        roles.pack(fill="x", pady=(0, 17))

        self.role_buttons = {}
        for label, value, symbol in [
            ("Client", "client", "♟"),
            ("Vendor", "vendor", "▥")
        ]:
            btn = tk.Button(
                roles, text=f"{symbol}   {label}",
                command=lambda v=value: self._select_role(v),
                relief="flat", bd=0, cursor="hand2",
                font=("Segoe UI Symbol", 11, "bold"),
                padx=12, pady=11,
                bg="#F4511E" if value == "client" else "#FFF0E6",
                fg="#FFFFFF" if value == "client" else self.DARK,
                activebackground="#FF7138",
                activeforeground="#FFFFFF"
            )
            btn.pack(side="left", fill="x", expand=True, padx=2)
            self.role_buttons[value] = btn

        self.username = self._field(panel, "♟", "Username")
        self.password = self._field(panel, "▣", "Password", show="*")
        self.password.bind("<Return>", lambda e: self.login())

        login_button = tk.Button(
            panel, text="Log in     →", command=self.login,
            bg="#F4511E", fg="#FFFFFF",
            activebackground="#D94316", activeforeground="#FFFFFF",
            relief="flat", bd=0, cursor="hand2",
            font=("Segoe UI", 11, "bold"), pady=13
        )
        login_button.pack(fill="x", pady=(13, 10))
        login_button.bind(
            "<Enter>", lambda e: login_button.configure(bg="#D94316")
        )
        login_button.bind(
            "<Leave>", lambda e: login_button.configure(bg="#F4511E")
        )

        tk.Button(
            panel, text="Create an account",
            command=lambda: RegisterWindow(self.app),
            bg="#FFFCF8", fg=self.ORANGE_DARK,
            activebackground="#FFFCF8", activeforeground="#B93612",
            relief="flat", bd=0, cursor="hand2",
            font=("Segoe UI", 10, "bold")
        ).pack()

        tk.Label(
            panel,
            text="Demo accounts: client1 / Client123  •  vendor1 / Vendor123",
            bg="#FFFCF8", fg="#A99A91",
            font=("Segoe UI", 8)
        ).pack(pady=(19, 0))

        self.username.focus_set()

    def _draw_background(self, event=None):
        canvas = self.background
        width = max(canvas.winfo_width(), 1)
        height = max(canvas.winfo_height(), 1)
        canvas.delete("all")

        start = (244, 81, 30)    # deep orange
        finish = (255, 190, 91)   # lighter orange
        strips = 160
        for i in range(strips):
            ratio = i / max(strips - 1, 1)
            color = "#%02x%02x%02x" % tuple(
                round(start[j] + (finish[j] - start[j]) * ratio)
                for j in range(3)
            )
            x1 = int(width * i / strips)
            x2 = int(width * (i + 1) / strips) + 1
            canvas.create_rectangle(
                x1, 0, x2, height, fill=color, outline=color
            )

        # Soft flowing orange ribbons to give the background more depth.
        canvas.create_polygon(
            0, int(height * .62),
            int(width * .25), int(height * .43),
            int(width * .58), int(height * .53),
            width, int(height * .27),
            width, int(height * .52),
            int(width * .63), int(height * .76),
            int(width * .27), int(height * .69),
            0, int(height * .88),
            smooth=True, fill="#FF7A32", outline=""
        )
        canvas.create_polygon(
            0, int(height * .78),
            int(width * .34), int(height * .57),
            int(width * .68), int(height * .69),
            width, int(height * .48),
            width, int(height * .67),
            int(width * .66), int(height * .91),
            int(width * .31), int(height * .82),
            0, height,
            smooth=True, fill="#F95B20", outline=""
        )

        # Small decorative sparkles.
        for x, y, size in [
            (width * .09, height * .28, 17),
            (width * .90, height * .16, 22),
            (width * .12, height * .88, 13)
        ]:
            x, y, size = int(x), int(y), int(size)
            canvas.create_polygon(
                x, y-size, x+size//4, y-size//4,
                x+size, y, x+size//4, y+size//4,
                x, y+size, x-size//4, y+size//4,
                x-size, y, x-size//4, y-size//4,
                fill="#FFE0A8", outline=""
            )

    def _select_role(self, value):
        self.role.set(value)
        for role, button in self.role_buttons.items():
            selected = role == value
            button.configure(
                bg="#F4511E" if selected else "#FFF0E6",
                fg="#FFFFFF" if selected else self.DARK
            )

    def _field(self, parent, icon, label, show=""):
        heading = tk.Frame(parent, bg="#FFFCF8")
        heading.pack(fill="x", pady=(8, 5))
        tk.Label(
            heading, text=icon, bg="#FFFCF8", fg="#71301B",
            font=("Segoe UI Symbol", 12, "bold"), width=2
        ).pack(side="left")
        tk.Label(
            heading, text=label, bg="#FFFCF8", fg=self.DARK,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        entry = tk.Entry(
            parent, width=39, show=show, bg="#FFFFFF", fg=self.DARK,
            insertbackground=self.DARK, relief="flat",
            highlightthickness=1, highlightbackground="#EADBD1",
            highlightcolor="#F4511E", font=("Segoe UI", 11)
        )
        entry.pack(fill="x", ipady=10)
        return entry

    def login(self):
        user = self.db.login(
            self.username.get(), self.password.get(), self.role.get()
        )
        if user is None:
            messagebox.showerror(
                "Login failed",
                "Wrong username, password or account type."
            )
            self.password.delete(0, "end")
        else:
            self.app.show_dashboard(user)


class RegisterWindow(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title("Create an account")
        self.configure(bg="#FFF9F5")
        self.resizable(False, False)
        self.role = tk.StringVar(value="client")
        tk.Label(self, text="Create your account", bg="#FFF9F5", fg="#2D211D",
                 font=("Segoe UI", 17, "bold")).grid(row=0, column=0, columnspan=2,
                                                    padx=22, pady=(20, 10))
        roles = tk.Frame(self, bg="#FFF9F5")
        roles.grid(row=1, column=0, columnspan=2, pady=5)
        tk.Radiobutton(roles, text="Client", variable=self.role, value="client",
                       bg="#FFF9F5").pack(side="left", padx=12)
        tk.Radiobutton(roles, text="Vendor", variable=self.role, value="vendor",
                       bg="#FFF9F5").pack(side="left", padx=12)
        self.entries = {}
        fields = ["Full name", "Username", "Password", "Confirm password",
                  "Stall name (vendor)", "Vendor key (vendor)"]
        for row, label in enumerate(fields, start=2):
            tk.Label(self, text=label, bg="#FFF9F5", fg="#51423B").grid(
                row=row, column=0, sticky="w", padx=20, pady=5)
            entry = tk.Entry(self, width=29,
                             show="*" if "assword" in label or "key" in label else "",
                             relief="flat", highlightthickness=1,
                             highlightbackground="#EADBD1")
            entry.grid(row=row, column=1, padx=20, pady=5, ipady=5)
            self.entries[label] = entry
        tk.Button(self, text="Create account", command=self.register,
                  bg="#F15A24", fg="white", relief="flat", padx=18, pady=9,
                  cursor="hand2").grid(row=8, column=0, columnspan=2, pady=18)

    def register(self):
        e = {label: entry.get() for label, entry in self.entries.items()}
        if e["Password"] != e["Confirm password"]:
            messagebox.showerror("Error", "Passwords do not match.", parent=self)
            return
        error = self.app.db.register(
            e["Username"], e["Full name"], e["Password"], self.role.get(),
            e["Stall name (vendor)"], e["Vendor key (vendor)"])
        if error:
            messagebox.showerror("Error", error, parent=self)
        else:
            messagebox.showinfo("Success", "Account created. You can now log in.", parent=self)
            self.destroy()


class ClientScreen(BaseScreen):
    PHOTO_FILES = {
        "adobo": "chicken_adobo.png",
        "sinigang": "pork_sinigang.png",
        "halo": "halo_halo.png",
        "coffee": "iced_coffee.png",
        "sandwich": "ham_cheese_sandwich.png",
        "fries": "cheesy_fries.png",
    }

    def build(self):
        self.photo_cache = {}
        self.quantity_vars = {}
        self.card_records = []
        shell = tk.Frame(self, bg="#FFE2CF")
        shell.pack(fill="both", expand=True, padx=15, pady=14)

        self.sidebar = tk.Frame(shell, bg="#FFFFFF", width=218,
                                highlightthickness=1, highlightbackground=self.LINE)
        self.sidebar.pack(side="left", fill="y", padx=(0, 14))
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg="#FFFFFF")
        brand.pack(fill="x", padx=17, pady=(22, 28))
        tk.Label(brand, text="✦", bg=self.ORANGE, fg="white",
                 font=("Segoe UI", 19, "bold"), width=2).pack(side="left")
        tk.Label(brand, text="CAFETERIA\nORDER SYSTEM", bg="#FFFFFF", fg=self.DARK,
                 font=("Segoe UI", 10, "bold"), justify="left").pack(side="left", padx=9)

        tk.Label(self.sidebar, text="YOUR CAFETERIA", bg="#FFFFFF", fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=19)
        store = tk.Frame(self.sidebar, bg="#FFF4EC", padx=10, pady=12)
        store.pack(fill="x", padx=12, pady=(8, 24))
        tk.Label(store, text="♧", bg="#FFF4EC", fg=self.ORANGE,
                 font=("Segoe UI", 16)).pack(side="left")
        tk.Label(store, text="Campus Cafeteria", bg="#FFF4EC", fg=self.DARK,
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)

        tk.Label(self.sidebar, text="MENU", bg="#FFFFFF", fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=19, pady=(0, 8))
        self.nav_buttons = {}
        for label, icon in [("Menu", "▦"), ("Cart", "🛒"), ("My Orders", "▤")]:
            self._nav_button(label, icon)

        profile = tk.Frame(self.sidebar, bg="#FFF4EC", padx=10, pady=12)
        profile.pack(side="bottom", fill="x", padx=12, pady=13)
        tk.Label(profile, text="●", bg="#FFF4EC", fg="#31A66B").pack(side="left")
        tk.Label(profile, text=f"{self.user.full_name}\nClient account",
                 bg="#FFF4EC", fg=self.DARK, justify="left",
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=7)
        tk.Button(profile, text="↪", command=self.app.show_login, bg="#FFF4EC",
                  fg=self.MUTED, relief="flat", cursor="hand2").pack(side="right")

        self.content = tk.Frame(shell, bg=self.BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.content, bg=self.BG)
        self.header.pack(fill="x", pady=(0, 13))
        greeting = tk.Frame(self.header, bg=self.BG)
        greeting.pack(side="left")
        tk.Label(greeting, text=f"Welcome, {self.user.full_name.split()[0]}!",
                 bg=self.BG, fg=self.DARK, font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(greeting, text="Good food. Good mood. Find your next favorite meal.",
                 bg=self.BG, fg=self.MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        right = tk.Frame(self.header, bg=self.BG)
        right.pack(side="right")
        tk.Button(right, text="Log out", command=self.app.show_login, bg="#FFFFFF",
                  fg=self.MUTED, relief="flat", padx=13, pady=9,
                  cursor="hand2").pack(side="left", padx=(0, 8))
        self.cart_badge = tk.Button(right, text="🛒  0", command=lambda: self.show_page("Cart"),
                                    bg=self.PALE, fg=self.ORANGE_DARK, relief="flat",
                                    padx=15, pady=9, font=("Segoe UI", 9, "bold"),
                                    cursor="hand2")
        self.cart_badge.pack(side="left")

        self.page_host = tk.Frame(self.content, bg="#F0F2F4")
        self.page_host.pack(fill="both", expand=True)
        self.add_doodle_background(self.page_host)
        self.show_page("Menu")

    def _nav_button(self, label, symbol):
        btn = tk.Button(self.sidebar, text=f"  {symbol}     {label}", anchor="w",
                        bg=self.ORANGE if label == "Menu" else "#FFFFFF",
                        fg="white" if label == "Menu" else self.DARK,
                        activebackground="#FF7A45", activeforeground="white",
                        relief="flat", bd=0, padx=15, pady=12,
                        font=("Segoe UI", 10, "bold" if label == "Menu" else "normal"),
                        cursor="hand2", command=lambda p=label: self.show_page(p))
        btn.pack(fill="x", padx=10, pady=3)
        self.nav_buttons[label] = btn

    def show_page(self, page):
        for label, btn in self.nav_buttons.items():
            active = label == page
            btn.configure(bg=self.ORANGE if active else "#FFFFFF",
                          fg="#FFFFFF" if active else self.DARK,
                          font=("Segoe UI", 10, "bold" if active else "normal"))
        for child in self.page_host.winfo_children():
            child.destroy()
        if page == "Menu":
            self._build_menu_page()
        elif page == "Cart":
            self._build_cart_page()
        elif page == "My Orders":
            self._build_orders_page()

    def _build_menu_page(self):
        # A functional search box is kept; unfinished category tabs were removed.
        search_row = tk.Frame(self.page_host, bg=self.BG)
        search_row.pack(fill="x", pady=(0, 12))
        tk.Label(search_row, text="Explore the menu", bg=self.BG, fg=self.DARK,
                 font=("Segoe UI", 15, "bold")).pack(side="left")
        search_wrap = tk.Frame(search_row, bg="#FFFFFF", highlightthickness=1,
                               highlightbackground=self.LINE)
        search_wrap.pack(side="right")
        tk.Label(search_wrap, text="⌕", bg="#FFFFFF", fg=self.ORANGE,
                 font=("Segoe UI", 16)).pack(side="left", padx=(10, 3))
        self.search_var = tk.StringVar()
        search = tk.Entry(search_wrap, textvariable=self.search_var, width=25,
                          bg="#FFFFFF", fg=self.DARK, relief="flat",
                          font=("Segoe UI", 9))
        search.pack(side="left", ipady=9, padx=(2, 10))
        search.insert(0, "")
        self.search_var.trace_add("write", lambda *_: self._filter_cards())

        # Orange gradient promotional banner.
        promo = tk.Canvas(
            self.page_host, height=92, highlightthickness=0, bd=0
        )
        promo.pack(fill="x", pady=(0, 14))

        promo.create_text(
            20, 31, anchor="w", text="Something delicious is waiting.",
            fill="#FFFFFF", font=("Segoe UI", 15, "bold"), tags="promo_text"
        )
        promo.create_text(
            21, 62, anchor="w",
            text="Browse the menu, add your favorites, and place your order.",
            fill="#FFF0E5", font=("Segoe UI", 9), tags="promo_text"
        )
        promo.create_text(
            0, 46, anchor="e", text="GOOD FOOD  ✦  GOOD MOOD",
            fill="#FFF0E5", font=("Segoe UI", 9, "bold"),
            tags="promo_tag"
        )

        def draw_client_gradient(event=None):
            promo.delete("gradient")
            width = max(promo.winfo_width(), 2)
            height = max(promo.winfo_height(), 2)
            start_color = (242, 83, 30)
            end_color = (255, 166, 79)
            for x in range(width):
                ratio = x / max(width - 1, 1)
                color = "#{:02x}{:02x}{:02x}".format(
                    int(start_color[0] + (end_color[0] - start_color[0]) * ratio),
                    int(start_color[1] + (end_color[1] - start_color[1]) * ratio),
                    int(start_color[2] + (end_color[2] - start_color[2]) * ratio),
                )
                promo.create_line(x, 0, x, height, fill=color, tags="gradient")
            promo.tag_lower("gradient")
            promo.coords("promo_tag", width - 18, height // 2)

        promo.bind("<Configure>", draw_client_gradient)

        self.cards_canvas = tk.Canvas(self.page_host, bg=self.BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.page_host, orient="vertical", command=self.cards_canvas.yview)
        self.cards_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.cards_canvas.pack(side="left", fill="both", expand=True)
        self.cards_frame = tk.Frame(self.cards_canvas, bg=self.BG)
        self.cards_window = self.cards_canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        self.cards_frame.bind("<Configure>", lambda e: self.cards_canvas.configure(
            scrollregion=self.cards_canvas.bbox("all")))
        self.cards_canvas.bind("<Configure>", lambda e: self.cards_canvas.itemconfigure(
            self.cards_window, width=e.width))
        self.cards_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Client catalog: load available products from every vendor.
        self.items = {item.item_id: item for item in self.db.get_menu()}
        self.card_records = []
        self.quantity_vars = {}
        for col in range(3):
            self.cards_frame.grid_columnconfigure(col, weight=1, uniform="food")
        for index, item in enumerate(self.items.values()):
            self._make_food_card(item, index // 3, index % 3)
        if not self.items:
            tk.Label(self.cards_frame, text="No menu items are available right now.",
                     bg=self.BG, fg=self.MUTED, font=("Segoe UI", 11)).pack(pady=40)
        self._update_cart_badge()

    def _on_mousewheel(self, event):
        if self.cards_canvas.winfo_exists():
            self.cards_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _photo_for_item(self, item):
        name = item.name.lower()
        if "adobo" in name:
            key = "adobo"
        elif "sinigang" in name:
            key = "sinigang"
        elif "halo" in name:
            key = "halo"
        elif "coffee" in name:
            key = "coffee"
        elif "sandwich" in name:
            key = "sandwich"
        elif "fries" in name:
            key = "fries"
        else:
            key = None
        if key is None:
            return None
        if key not in self.photo_cache:
            path = Path(__file__).parent / "food_images" / self.PHOTO_FILES[key]
            try:
                self.photo_cache[key] = tk.PhotoImage(file=str(path)).subsample(2, 2)
            except tk.TclError:
                self.photo_cache[key] = None
        return self.photo_cache[key]

    def _make_food_card(self, item, row, col):
        card = tk.Frame(self.cards_frame, bg="#FFFFFF",
                        highlightbackground="#F0E2D8", highlightthickness=1)
        card.grid(row=row, column=col, sticky="nsew", padx=7, pady=7)
        card.bind("<Enter>", lambda e, c=card: c.configure(highlightbackground="#F5B18F"))
        card.bind("<Leave>", lambda e, c=card: c.configure(highlightbackground="#F0E2D8"))

        photo = self._photo_for_item(item)
        if photo:
            photo_label = tk.Label(card, image=photo, bg="#FFFFFF", bd=0)
            photo_label.image = photo
            photo_label.pack(fill="x", padx=8, pady=(8, 5))
        else:
            tk.Label(card, text="🍽", bg="#FFF0E6", fg=self.ORANGE,
                     font=("Segoe UI Emoji", 38), height=3).pack(fill="x", padx=8, pady=(8, 5))

        info = tk.Frame(card, bg="#FFFFFF")
        info.pack(fill="x", padx=11, pady=(2, 10))
        tk.Label(info, text=item.name, bg="#FFFFFF", fg=self.DARK,
                 font=("Segoe UI", 10, "bold"), anchor="w",
                 wraplength=230).pack(fill="x", pady=(0, 5))
        tk.Label(info, text=f"₱{item.price:.2f}", bg="#FFFFFF", fg=self.ORANGE_DARK,
                 font=("Segoe UI", 12, "bold")).pack(side="left")

        controls = tk.Frame(info, bg="#FFFFFF")
        controls.pack(side="right")
        qty_var = tk.IntVar(value=1)
        self.quantity_vars[item.item_id] = qty_var
        self._small_button(controls, "−", lambda v=qty_var: v.set(max(1, v.get()-1)),
                           bg="#FFF0E7", fg=self.DARK).pack(side="left")
        tk.Label(controls, textvariable=qty_var, bg="#FFFFFF", fg=self.DARK,
                 width=2, font=("Segoe UI", 9, "bold")).pack(side="left")
        self._small_button(controls, "+", lambda v=qty_var: v.set(v.get()+1),
                           bg=self.ORANGE, fg="#FFFFFF").pack(side="left")
        self.button(controls, "Add", lambda it=item, v=qty_var: self._add_card_item(it, v.get()),
                    primary=True, compact=True).pack(side="left", padx=(7, 0))
        self.card_records.append((card, item.name.lower()))

    def _small_button(self, parent, text, command, bg, fg):
        btn = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                        activebackground="#FFD8C4", relief="flat", bd=0,
                        width=2, pady=4, cursor="hand2",
                        font=("Segoe UI", 10, "bold"))
        return btn

    def _filter_cards(self):
        query = self.search_var.get().strip().lower()
        for card, name in self.card_records:
            if query in name:
                card.grid()
            else:
                card.grid_remove()

    def _add_card_item(self, item, qty):
        try:
            self.user.add_to_cart(item, qty)
        except ValueError as error:
            messagebox.showerror("Unable to add item", str(error))
            return
        self._update_cart_badge()
        self._toast(f"{qty} × {item.name} added to your cart")

    def _toast(self, message):
        toast = tk.Label(self, text=message, bg="#2D211D", fg="#FFFFFF",
                         padx=18, pady=10, font=("Segoe UI", 9, "bold"))
        toast.place(relx=.98, rely=.94, anchor="se")
        self.after(1800, lambda: toast.destroy() if toast.winfo_exists() else None)

    def _update_cart_badge(self):
        count = sum(qty for _, qty in self.user.get_cart())
        if hasattr(self, "cart_badge") and self.cart_badge.winfo_exists():
            self.cart_badge.configure(text=f"🛒  Cart  ({count})")

    def _build_cart_page(self):
        self.page_heading(self.page_host, "Your Cart", "Review your items before placing an order.")
        panel = tk.Frame(self.page_host, bg="#F6F7F8", padx=15, pady=13,
                         highlightbackground=self.LINE, highlightthickness=1)
        panel.pack(fill="both", expand=True)
        self.add_doodle_background(panel)
        self.cart_table = self.make_table(panel, {
            "name": ("Food item", 310), "qty": ("Quantity", 90),
            "price": ("Price", 110), "subtotal": ("Subtotal", 130)})
        self.cart_table.pack(fill="both", expand=True, pady=8)
        footer = tk.Frame(panel, bg="#F6F7F8")
        footer.pack(fill="x", pady=(8, 0))
        self.total_label = tk.Label(footer, text="Total: ₱0.00", bg="#F6F7F8",
                                    fg=self.DARK, font=("Segoe UI", 14, "bold"))
        self.total_label.pack(side="left")
        self.button(footer, "Place order", self.place_order, primary=True).pack(side="right")
        self.button(footer, "Remove selected", self.remove_from_cart).pack(side="right", padx=7)
        self.load_cart()

    def _build_orders_page(self):
        self.page_heading(self.page_host, "My Orders", "Track the orders you have placed.")
        panel = tk.Frame(self.page_host, bg="#F6F7F8", padx=15, pady=13,
                         highlightbackground=self.LINE, highlightthickness=1)
        panel.pack(fill="both", expand=True)
        self.add_doodle_background(panel)
        self.order_table = self.make_table(panel, {
            "id": ("Order #", 75), "stall": ("Stall", 150), "items": ("Items", 260),
            "total": ("Total", 100), "status": ("Status", 110), "date": ("Date", 160)})
        self.order_table.pack(fill="both", expand=True, pady=8)
        footer = tk.Frame(panel, bg="#FFFFFF")
        footer.pack(fill="x")
        self.button(footer, "Cancel order", self.cancel_order).pack(side="left")
        self.button(footer, "Refresh", self.load_orders, primary=True).pack(side="right")
        self.load_orders()

    def load_cart(self):
        if not hasattr(self, "cart_table") or not self.cart_table.winfo_exists():
            return
        self.clear(self.cart_table)
        for item, qty in self.user.get_cart():
            self.cart_table.insert("", "end", iid=item.item_id, values=(
                item.name, qty, f"₱{item.price:.2f}", f"₱{item.price * qty:.2f}"))
        self.total_label.configure(text=f"Total: ₱{self.user.cart_total():.2f}")
        self._update_cart_badge()

    def remove_from_cart(self):
        item_id = self.selected(self.cart_table)
        if item_id is not None:
            self.user.remove_from_cart(item_id)
            self.load_cart()

    def place_order(self):
        try:
            order_ids = self.db.place_order(self.user)
        except ValueError as error:
            messagebox.showerror("Unable to place order", str(error))
            return
        messagebox.showinfo("Order placed", f"Order number(s): {order_ids}\nPlease pay at the counter.")
        self._update_cart_badge()
        self.show_page("Menu")

    def load_orders(self):
        if not hasattr(self, "order_table") or not self.order_table.winfo_exists():
            return
        self.clear(self.order_table)
        for order in self.db.get_orders(self.user):
            self.order_table.insert("", "end", iid=order["id"], values=(
                order["id"], order["stall_name"], order["items"],
                f"₱{order['total']:.2f}", order["status"], order["created_at"]))

    def cancel_order(self):
        order_id = self.selected(self.order_table)
        if order_id is None:
            return
        status = self.order_table.item(order_id, "values")[4]
        if status != "Pending":
            messagebox.showerror("Cannot cancel", "Only pending orders can be cancelled.")
        elif messagebox.askyesno("Cancel order", f"Cancel order #{order_id}?"):
            self.db.update_status(order_id, "Cancelled")
            self.load_orders()


class VendorScreen(BaseScreen):
    STATUSES = ["Pending", "Preparing", "Ready", "Completed", "Cancelled"]

    def build(self):
        # Warm orange vendor workspace with a gradient header and clean white panels.
        self.configure(bg="#FFF3E9")

        shell = tk.Frame(self, bg="#FFF3E9")
        shell.pack(fill="both", expand=True, padx=20, pady=18)

        # Gradient banner
        banner = tk.Canvas(shell, height=104, highlightthickness=0, bd=0)
        banner.pack(fill="x", pady=(0, 13))

        logout = tk.Button(
            banner, text="↪  Log out", command=self.app.show_login,
            bg="#FFFFFF", fg="#D94716", activebackground="#FFF0E6",
            activeforeground="#D94716", relief="flat", bd=0,
            padx=17, pady=9, cursor="hand2",
            font=("Segoe UI", 9, "bold")
        )
        logout_window = banner.create_window(0, 52, window=logout, anchor="e")

        def draw_banner_gradient(event=None):
            banner.delete("gradient")
            width = max(banner.winfo_width(), 2)
            height = max(banner.winfo_height(), 2)
            left = (255, 111, 35)
            right = (255, 177, 82)
            for x in range(width):
                ratio = x / max(width - 1, 1)
                color = "#{:02x}{:02x}{:02x}".format(
                    int(left[0] + (right[0] - left[0]) * ratio),
                    int(left[1] + (right[1] - left[1]) * ratio),
                    int(left[2] + (right[2] - left[2]) * ratio),
                )
                banner.create_line(x, 0, x, height, fill=color, tags="gradient")
            banner.create_text(
                25, 37, anchor="w", text=self.user.get_welcome(),
                fill="#FFFFFF", font=("Segoe UI", 19, "bold")
            )
            banner.create_text(
                27, 72, anchor="w",
                text="Manage orders, update order status, and keep your menu fresh.",
                fill="#FFF1E7", font=("Segoe UI", 9)
            )
            banner.coords(logout_window, width - 25, 52)

        banner.bind("<Configure>", draw_banner_gradient)

        workspace = tk.Frame(shell, bg="#FFF3E9")
        workspace.pack(fill="both", expand=True)

        heading = tk.Frame(workspace, bg="#FFF3E9")
        heading.pack(fill="x", pady=(0, 9))
        tk.Label(
            heading, text="VENDOR WORKSPACE", bg="#FFF3E9", fg="#B75A2D",
            font=("Segoe UI", 9, "bold")
        ).pack(side="left")
        tk.Label(
            heading, text="Your business at a glance", bg="#FFF3E9", fg="#897A72",
            font=("Segoe UI", 9)
        ).pack(side="right")

        tabs = ttk.Notebook(workspace)
        tabs.pack(fill="both", expand=True)

        orders_tab = tk.Frame(tabs, bg="#F4F5F6", padx=18, pady=17)
        menu_tab = tk.Frame(tabs, bg="#F4F5F6", padx=18, pady=17)
        self.add_doodle_background(orders_tab)
        self.add_doodle_background(menu_tab)
        tabs.add(orders_tab, text="▣  Orders")
        tabs.add(menu_tab, text="▤  My Menu")

        # Orders panel
        orders_heading = tk.Frame(orders_tab, bg="#F4F5F6")
        orders_heading.pack(fill="x", pady=(0, 11))
        tk.Label(
            orders_heading, text="Incoming orders", bg="#FFFFFF", fg=self.DARK,
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        tk.Label(
            orders_heading, text="Review customer purchases and update their progress.",
            bg="#FFFFFF", fg=self.MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        # Pack the footer BEFORE the expanding table. Tkinter's pack geometry
        # manager reserves the footer space first, keeping all status controls visible.
        order_actions = tk.Frame(
            orders_tab, bg="#FFF4EC", padx=12, pady=10,
            highlightbackground="#F4D8C7", highlightthickness=1
        )
        order_actions.pack(fill="x", side="bottom", pady=(8, 0))

        table_wrap = tk.Frame(
            orders_tab, bg="#FFFFFF", highlightbackground="#F0E2D8",
            highlightthickness=1
        )
        table_wrap.pack(fill="both", expand=True, pady=(0, 4))
        table_wrap.configure(bg="#F4F5F6")
        self.add_doodle_background(table_wrap)
        self.order_table = self.make_table(table_wrap, {
            "id": ("Order #", 80), "client": ("Customer", 170),
            "items": ("Items", 330), "total": ("Total", 110),
            "status": ("Status", 130), "date": ("Date", 190)
        })
        self.order_table.pack(fill="both", expand=True, padx=1, pady=1)

        tk.Label(
            order_actions, text="ORDER STATUS", bg="#FFF4EC",
            fg=self.ORANGE_DARK, font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 10))

        self.status = ttk.Combobox(
            order_actions, values=self.STATUSES, state="readonly", width=17
        )
        self.status.set("Preparing")
        self.status.pack(side="left", padx=(0, 10), ipady=5)

        update_status_btn = self.button(
            order_actions, "✓  Update Status", self.update_status,
            primary=True
        )
        update_status_btn.configure(
            font=("Segoe UI", 10, "bold"), padx=18, pady=11
        )
        update_status_btn.pack(side="left", padx=(0, 10))

        # Quick status buttons for the commonly used order states.
        for label, status_value in [
            ("Preparing", "Preparing"),
            ("Cancelled", "Cancelled"),
            ("Completed", "Completed")
        ]:
            quick_btn = self.button(
                order_actions, f"Set {label}",
                lambda value=status_value: self.update_status_to(value),
                primary=(status_value == "Completed"), compact=True
            )
            quick_btn.pack(side="left", padx=3)

        self.button(
            order_actions, "↻  Refresh Orders", self.load_orders
        ).pack(side="right")

        # Menu management panel
        menu_heading = tk.Frame(menu_tab, bg="#F4F5F6")
        menu_heading.pack(fill="x", pady=(0, 11))
        tk.Label(
            menu_heading, text="Manage your menu", bg="#FFFFFF", fg=self.DARK,
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        tk.Label(
            menu_heading, text="Only your own products appear here. The client menu shows products from all vendors.",
            bg="#FFFFFF", fg=self.MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        # Keep product-editing controls in a fixed footer so they remain
        # visible below the table, even when the window is resized.
        form_card = tk.Frame(
            menu_tab, bg="#FFF4EC", padx=14, pady=13,
            highlightbackground="#F4D8C7", highlightthickness=1
        )
        form_card.pack(fill="x", side="bottom", pady=(10, 8))
        self.fields = {}
        for col, label in enumerate(["Name", "Price", "Stock"]):
            tk.Label(
                form_card, text=label, bg="#FFF4EC", fg=self.DARK,
                font=("Segoe UI", 9, "bold")
            ).grid(row=0, column=col * 2, padx=(5, 7), sticky="w")
            entry = tk.Entry(
                form_card, width=30 if label == "Name" else 14,
                bg="#FFFFFF", fg=self.DARK, insertbackground=self.ORANGE,
                relief="flat", highlightthickness=1,
                highlightbackground="#EADBD1", highlightcolor=self.ORANGE,
                font=("Segoe UI", 10)
            )
            entry.grid(row=0, column=col * 2 + 1, padx=(0, 14), ipady=7)
            self.fields[label] = entry

        actions = tk.Frame(menu_tab, bg="#FFF4EC", padx=12, pady=10,
                           highlightbackground="#F4D8C7", highlightthickness=1)
        actions.pack(fill="x", side="bottom", pady=(0, 8))
        self.button(
            actions, "＋  Add new item", self.add_item, primary=True
        ).pack(side="left")
        update_products_btn = self.button(
            actions, "✓  Update Products", self.update_item, primary=True
        )
        update_products_btn.configure(
            font=("Segoe UI", 10, "bold"), padx=22, pady=11
        )
        update_products_btn.pack(side="left", padx=8)
        self.button(
            actions, "✕  Delete selected", self.delete_item
        ).pack(side="right")

        menu_table_wrap = tk.Frame(
            menu_tab, bg="#FFFFFF", highlightbackground="#F0E2D8",
            highlightthickness=1
        )
        menu_table_wrap.pack(fill="both", expand=True, pady=(0, 4))
        menu_table_wrap.configure(bg="#F4F5F6")
        self.add_doodle_background(menu_table_wrap)
        self.menu_table = self.make_table(menu_table_wrap, {
            "name": ("Item", 360), "price": ("Price (₱)", 140),
            "stock": ("Stock", 120)
        })
        self.menu_table.pack(fill="both", expand=True, padx=1, pady=1)
        self.menu_table.bind("<<TreeviewSelect>>", self.fill_form)

        self.load_orders()
        self.load_menu()

    def load_orders(self):
        self.clear(self.order_table)
        for order in self.db.get_orders(self.user):
            self.order_table.insert("", "end", iid=order["id"], values=(
                order["id"], order["client_name"], order["items"],
                f"₱{order['total']:.2f}", order["status"], order["created_at"]))

    def update_status(self):
        self.update_status_to(self.status.get())

    def update_status_to(self, new_status):
        order_id = self.selected(self.order_table)
        if order_id is None:
            return
        current = self.order_table.item(order_id, "values")[4]
        if current in ("Completed", "Cancelled"):
            messagebox.showerror("Order closed", f"This order is already {current}.")
            return
        self.db.update_status(order_id, new_status)
        self.load_orders()

    def load_menu(self):
        self.clear(self.menu_table)
        # Vendor catalog: show only products owned by the signed-in vendor.
        for item in self.db.get_menu(self.user.user_id):
            self.menu_table.insert("", "end", iid=item.item_id,
                                   values=(item.name, f"{item.price:.2f}", item.stock))

    def fill_form(self, event=None):
        selection = self.menu_table.selection()
        if selection:
            for label, value in zip(["Name", "Price", "Stock"],
                                    self.menu_table.item(selection[0], "values")):
                self.fields[label].delete(0, "end")
                self.fields[label].insert(0, value)

    def form_values(self):
        return (self.fields["Name"].get().strip(),
                self.fields["Price"].get(), self.fields["Stock"].get())

    def add_item(self):
        name, price, stock = self.form_values()
        try:
            if not name:
                raise ValueError("Please enter an item name.")
            self.db.add_item(self.user, name, price, stock)
        except ValueError as error:
            messagebox.showerror("Invalid item", str(error))
            return
        self.load_menu()
        messagebox.showinfo("Saved", "New menu item added.")

    def update_item(self):
        item_id = self.selected(self.menu_table)
        if item_id is None:
            return
        try:
            self.db.update_item(self.user, item_id, *self.form_values())
        except ValueError as error:
            messagebox.showerror("Invalid item", str(error))
            return
        self.load_menu()
        messagebox.showinfo("Saved", "Menu item updated.")

    def delete_item(self):
        item_id = self.selected(self.menu_table)
        if item_id is None:
            return
        password = simpledialog.askstring("Confirm deletion",
                                          "Enter your password to delete this item:", show="*")
        if password is None:
            return
        if not self.user.check_password(password):
            messagebox.showerror("Incorrect password", "The password is not correct.")
            return
        self.db.delete_item(self.user, item_id)
        self.load_menu()
        messagebox.showinfo("Deleted", "Menu item removed.")