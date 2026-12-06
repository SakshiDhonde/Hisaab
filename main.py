 
import tkinter as tk
from tkinter import ttk, messagebox

from modules.members import get_all_members, add_member
from modules.auth import authenticate_user, register_user
from modules.groups import create_group, get_all_groups, get_group_members
from modules.expenses import get_group_expenses, add_expense
from modules.reports import get_group_report
from modules.balances import get_group_balances, get_settle_up
from modules.settlements import add_settlement, get_group_settlements


BG = "#101426"
SIDEBAR = "#171D35"
CARD = "#202945"
PURPLE = "#8067F7"
TEXT = "#FFFFFF"
MUTED = "#AAB3CC"
GREEN = "#35C99A"


class LoginWindow:

    def __init__(self, root):
        self.root = root
        self.root.title("HISAAB | Login")
        self.root.geometry("500x700")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        card = tk.Frame(root, bg=CARD, padx=35, pady=30)
        card.place(relx=0.5, rely=0.5, anchor="center",
                   width=400, height=620)

        tk.Label(card, text="✦ HISAAB", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 27, "bold")).pack(pady=(10, 5))
        tk.Label(card, text="GROUP EXPENSE MANAGER",
                 bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(pady=(0, 30))
        tk.Label(card, text="Welcome Back!", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(card, text="Login to continue to your account",
                 bg=CARD, fg=MUTED).pack(anchor="w", pady=(4, 20))

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        tk.Label(card, text="Username", bg=CARD, fg=TEXT).pack(anchor="w")
        tk.Entry(card, textvariable=self.username_var,
                 bg="#303B5A", fg="white",
                 insertbackground="white", relief="flat").pack(
                     fill="x", ipady=10)

        tk.Label(card, text="Password", bg=CARD, fg=TEXT).pack(
            anchor="w", pady=(17, 6))
        tk.Entry(card, textvariable=self.password_var, show="*",
                 bg="#303B5A", fg="white",
                 insertbackground="white", relief="flat").pack(
                     fill="x", ipady=10)

        tk.Button(card, text="LOGIN", command=self.login,
                  bg=PURPLE, fg="white", relief="flat",
                  font=("Segoe UI", 11, "bold"),
                  cursor="hand2", pady=12).pack(
                      fill="x", pady=(25, 12))

        tk.Button(card, text="Create New Account",
                  command=self.open_register,
                  bg=CARD, fg="#A99AFF", relief="flat",
                  font=("Segoe UI", 10, "bold"),
                  cursor="hand2").pack()

        tk.Label(card, text="Secure • Simple • Shared Expenses",
                 bg=CARD, fg=MUTED,
                 font=("Segoe UI", 8)).pack(side="bottom", pady=15)

    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            messagebox.showwarning("Login", "Enter username and password.")
            return

        try:
            user = authenticate_user(username, password)
            if user:
                messagebox.showinfo("Welcome", "Login successful!")
                for widget in self.root.winfo_children():
                    widget.destroy()
                HisaabApp(self.root)
            else:
                messagebox.showerror(
                    "Login Failed", "Invalid username or password."
                )
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def open_register(self):
        window = tk.Toplevel(self.root)
        window.title("Create Account")
        window.geometry("400x390")
        window.configure(bg=CARD)
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()

        tk.Label(window, text="CREATE ACCOUNT",
                 bg=CARD, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(pady=20)

        username_var = tk.StringVar()
        password_var = tk.StringVar()
        confirm_var = tk.StringVar()

        fields = [
            ("Username", username_var, ""),
            ("Password (Minimum 8 characters)", password_var, "*"),
            ("Confirm Password", confirm_var, "*")
        ]

        for label, variable, hidden in fields:
            tk.Label(window, text=label, bg=CARD, fg=TEXT).pack(
                anchor="w", padx=35, pady=(8, 5))
            tk.Entry(window, textvariable=variable, show=hidden,
                     bg="#303B5A", fg="white",
                     insertbackground="white", relief="flat").pack(
                         fill="x", padx=35, ipady=8)

        def create_account():
            username = username_var.get().strip()
            password = password_var.get()
            confirm = confirm_var.get()

            if not username or not password or not confirm:
                messagebox.showwarning(
                    "Register", "Fill all fields.", parent=window)
                return
            if len(password) < 8:
                messagebox.showwarning(
                    "Register",
                    "Password must be at least 8 characters.",
                    parent=window)
                return
            if password != confirm:
                messagebox.showwarning(
                    "Register", "Passwords do not match.", parent=window)
                return

            try:
                register_user(username, password)
                messagebox.showinfo(
                    "Success", "Account created! Please login.",
                    parent=window)
                self.username_var.set(username)
                self.password_var.set("")
                window.destroy()
            except ValueError as e:
                messagebox.showerror(
                    "Register Failed", str(e), parent=window)
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=window)

        tk.Button(window, text="CREATE ACCOUNT",
                  command=create_account,
                  bg=PURPLE, fg="white", relief="flat",
                  font=("Segoe UI", 11, "bold"),
                  pady=11).pack(fill="x", padx=35, pady=22)


class HisaabApp:

    def __init__(self, root):
        self.root = root
        self.root.title("HISAAB | Expense Manager")
        self.root.state("zoomed")
        self.root.minsize(1050, 680)
        self.root.configure(bg=BG)

        self.setup_style()
        self.create_layout()
        self.show_dashboard()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=CARD,
            foreground=TEXT,
            fieldbackground=CARD,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background=PURPLE,
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=10
        )
        style.map(
            "Treeview",
            background=[("selected", PURPLE)],
            foreground=[("selected", "white")]
        )

    def create_layout(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar, text="✦ HISAAB",
            bg=SIDEBAR, fg="white",
            font=("Segoe UI", 23, "bold")
        ).pack(pady=(20, 5))

        tk.Label(
            self.sidebar, text="EXPENSE MANAGER",
            bg=SIDEBAR, fg=MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(pady=(0, 15))

        tk.Button(
            self.sidebar,
            text="↪  LOGOUT",
            command=self.logout,
            bg="#B83250",
            fg="white",
            activebackground="#D64561",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            pady=9
        ).pack(fill="x", padx=12, pady=(0, 12))

        menu = [
            ("⌂  Dashboard", self.show_dashboard),
            ("♙  Members", self.show_members),
            ("＋  Add Member", self.add_member_window),
            ("▦  Groups", self.show_groups),
            ("＋  Create Group", self.create_group_window),
            ("＋  Add Expense", self.add_expense_window),
            ("▤  Expenses", self.show_expenses),
            ("⇄  Balances", self.show_balances),
            ("₹  Record Settlement", self.record_settlement),
            ("◷  Settlement History", self.show_settlements),
            ("▧  Reports", self.show_reports),
        ]

        for label, command in menu:
            tk.Button(
                self.sidebar, text=label, command=command,
                bg=SIDEBAR, fg=TEXT,
                activebackground=PURPLE,
                activeforeground="white",
                relief="flat", anchor="w",
                padx=22, pady=9,
                font=("Segoe UI", 10, "bold"),
                cursor="hand2"
            ).pack(fill="x", padx=10, pady=1)

        tk.Label(
            self.sidebar, text="Version 1.0",
            bg=SIDEBAR, fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(side="bottom", pady=12)

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="right", fill="both", expand=True)

    def logout(self):
        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if confirm:
            for widget in self.root.winfo_children():
                widget.destroy()

            self.root.state("normal")
            self.root.geometry("500x700")
            self.root.resizable(False, False)
            LoginWindow(self.root)

    def clear_main(self):
        for widget in self.main.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle="Manage your expenses easily"):
        self.clear_main()

        tk.Label(
            self.main, text=title, bg=BG, fg=TEXT,
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", padx=30, pady=(25, 3))

        tk.Label(
            self.main, text=subtitle, bg=BG, fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=32, pady=(0, 22))

    def make_card(self, parent, title, value, color=PURPLE):
        card = tk.Frame(
            parent, bg=CARD, padx=18, pady=17,
            highlightthickness=1, highlightbackground="#2B3655"
        )
        card.pack(side="left", fill="both", expand=True, padx=8)

        tk.Label(
            card, text=title, bg=CARD, fg=MUTED,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        tk.Label(
            card, text=value, bg=CARD, fg=color,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", pady=(10, 0))

    def table(self, columns, headings, rows):
        container = tk.Frame(self.main, bg=BG)
        container.pack(fill="both", expand=True, padx=30, pady=15)

        tree = ttk.Treeview(container, columns=columns, show="headings")

        for col, heading in zip(columns, headings):
            tree.heading(col, text=heading)
            tree.column(col, width=140, anchor="center")

        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=tree.yview
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for row in rows:
            tree.insert("", "end", values=row)

        return tree

    def show_dashboard(self):
        self.heading(
            "Welcome to Hisaab",
            "Your money, groups and shared expenses at a glance"
        )

        try:
            members = get_all_members()
            groups = get_all_groups()

            all_expenses = []
            group_totals = []

            for group in groups:
                expenses = get_group_expenses(group["group_id"])
                group_total = sum(
                    float(e["total_amount"]) for e in expenses
                )
                group_totals.append((group["group_name"], group_total))

                for expense in expenses:
                    all_expenses.append((group["group_name"], expense))

            expenses_count = len(all_expenses)
            total = sum(
                float(e["total_amount"]) for _, e in all_expenses
            )

            cards = tk.Frame(self.main, bg=BG)
            cards.pack(fill="x", padx=24, pady=(2, 14))

            self.make_card(cards, "TOTAL MEMBERS", str(len(members)), "#9B8AFB")
            self.make_card(cards, "TOTAL GROUPS", str(len(groups)), GREEN)
            self.make_card(cards, "TOTAL EXPENSES", str(expenses_count), "#F2B84B")
            self.make_card(cards, "TOTAL SPENDING", f"₹{total:,.2f}", "#FF829D")

            middle = tk.Frame(self.main, bg=BG)
            middle.pack(fill="both", expand=True, padx=30, pady=(8, 8))

            chart_card = tk.Frame(middle, bg=CARD, padx=18, pady=16)
            chart_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

            tk.Label(
                chart_card, text="Spending by Group",
                bg=CARD, fg=TEXT,
                font=("Segoe UI", 14, "bold")
            ).pack(anchor="w")

            tk.Label(
                chart_card,
                text="Compare total expenses across your groups",
                bg=CARD, fg=MUTED,
                font=("Segoe UI", 9)
            ).pack(anchor="w", pady=(3, 10))

            chart = tk.Canvas(
                chart_card, bg=CARD,
                highlightthickness=0, height=230
            )
            chart.pack(fill="both", expand=True)

            def draw_chart(event=None):
                chart.delete("all")
                width = max(chart.winfo_width(), 320)
                height = max(chart.winfo_height(), 210)

                chart_totals = sorted(
                    group_totals,
                    key=lambda item: item[1],
                    reverse=True
                )[:5]

                if not chart_totals:
                    chart.create_text(
                        width / 2, height / 2,
                        text="No group expenses yet",
                        fill=MUTED,
                        font=("Segoe UI", 11)
                    )
                    return

                max_value = max(value for _, value in chart_totals) or 1
                left = 12
                label_width = min(125, width * 0.34)
                bar_left = left + label_width
                bar_right = width - 65
                bar_width = max(bar_right - bar_left, 70)
                row_height = min(42, (height - 20) / len(chart_totals))

                for index, (name, value) in enumerate(chart_totals):
                    y = 18 + index * row_height
                    short_name = name if len(name) <= 16 else name[:14] + "…"

                    chart.create_text(
                        left, y + 10,
                        text=short_name, anchor="w",
                        fill=MUTED, font=("Segoe UI", 9)
                    )

                    chart.create_rectangle(
                        bar_left, y, bar_left + bar_width, y + 19,
                        fill="#303B5A", outline=""
                    )

                    current_width = (value / max_value) * bar_width

                    chart.create_rectangle(
                        bar_left, y, bar_left + current_width, y + 19,
                        fill=PURPLE, outline=""
                    )

                    chart.create_text(
                        width - 8, y + 10,
                        text=f"₹{value:,.0f}",
                        anchor="e", fill=TEXT,
                        font=("Segoe UI", 9, "bold")
                    )

            chart.bind("<Configure>", draw_chart)
            self.root.after(100, draw_chart)

            recent_card = tk.Frame(
                middle, bg=CARD, padx=18, pady=16, width=300
            )
            recent_card.pack(side="right", fill="both", padx=(8, 0))
            recent_card.pack_propagate(False)

            tk.Label(
                recent_card, text="Recent Expenses",
                bg=CARD, fg=TEXT,
                font=("Segoe UI", 14, "bold")
            ).pack(anchor="w")

            tk.Label(
                recent_card,
                text="Latest activity across all groups",
                bg=CARD, fg=MUTED,
                font=("Segoe UI", 9)
            ).pack(anchor="w", pady=(3, 10))

            recent = sorted(
                all_expenses,
                key=lambda item: str(
                    item[1].get("expense_date", "")
                ),
                reverse=True
            )[:5]

            if not recent:
                tk.Label(
                    recent_card, text="No expenses added yet",
                    bg=CARD, fg=MUTED,
                    font=("Segoe UI", 10)
                ).pack(anchor="w", pady=18)

            else:
                for group_name, expense in recent:
                    item = tk.Frame(
                        recent_card, bg="#293451", padx=10, pady=8
                    )
                    item.pack(fill="x", pady=4)

                    top = tk.Frame(item, bg="#293451")
                    top.pack(fill="x")

                    tk.Label(
                        top,
                        text=str(expense.get("description", "Expense")),
                        bg="#293451", fg=TEXT,
                        font=("Segoe UI", 9, "bold"),
                        anchor="w"
                    ).pack(side="left", fill="x", expand=True)

                    tk.Label(
                        top,
                        text=f"₹{float(expense.get('total_amount', 0)):,.2f}",
                        bg="#293451", fg=GREEN,
                        font=("Segoe UI", 9, "bold")
                    ).pack(side="right")

                    tk.Label(
                        item,
                        text=f"{group_name}  •  {expense.get('paid_by_name', '')}",
                        bg="#293451", fg=MUTED,
                        font=("Segoe UI", 8), anchor="w"
                    ).pack(anchor="w", pady=(3, 0))

            action_area = tk.Frame(self.main, bg=BG)
            action_area.pack(fill="x", padx=25, pady=(4, 18))

            tk.Label(
                action_area, text="Quick Actions",
                bg=BG, fg=TEXT,
                font=("Segoe UI", 14, "bold")
            ).pack(anchor="w", padx=5, pady=(0, 8))

            buttons = tk.Frame(action_area, bg=BG)
            buttons.pack(fill="x")

            for label, command, color in [
                ("＋  Add Expense", self.add_expense_window, PURPLE),
                ("＋  Add Member", self.add_member_window, "#3979D8"),
                ("＋  Create Group", self.create_group_window, "#238D72"),
                ("⇄  Balances", self.show_balances, "#B7791F"),
                ("▧  Reports", self.show_reports, "#A34E86")
            ]:
                tk.Button(
                    buttons, text=label, command=command,
                    bg=color, fg="white",
                    activebackground=color,
                    activeforeground="white",
                    relief="flat", padx=12, pady=11,
                    font=("Segoe UI", 9, "bold"),
                    cursor="hand2", bd=0
                ).pack(side="left", padx=5, fill="x", expand=True)

        except Exception as e:
            messagebox.showerror("Dashboard Error", str(e))

    def add_member_window(self):
        self.heading("Add New Member", "Register a new member")

        form = tk.Frame(self.main, bg=CARD, padx=30, pady=25)
        form.pack(fill="x", padx=40, pady=10)

        name_var = tk.StringVar()
        phone_var = tk.StringVar()

        tk.Label(
            form, text="Member Name", bg=CARD, fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(5, 5))

        tk.Entry(
            form, textvariable=name_var,
            bg="#303B5A", fg="white",
            insertbackground="white", relief="flat",
            font=("Segoe UI", 11)
        ).pack(fill="x", ipady=9)

        tk.Label(
            form, text="Mobile Number", bg=CARD, fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(18, 5))

        tk.Entry(
            form, textvariable=phone_var,
            bg="#303B5A", fg="white",
            insertbackground="white", relief="flat",
            font=("Segoe UI", 11)
        ).pack(fill="x", ipady=9)

        def save_member():
            name = name_var.get().strip()
            phone = phone_var.get().strip()

            if not name:
                messagebox.showwarning("Warning", "Enter member name")
                return

            if not phone.isdigit() or len(phone) != 10:
                messagebox.showwarning(
                    "Warning",
                    "Enter a valid 10-digit mobile number"
                )
                return

            try:
                add_member(name, phone)
                messagebox.showinfo("Success", "Member added successfully!")
                self.show_members()

            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(
            form, text="SAVE MEMBER",
            command=save_member,
            bg=PURPLE, fg="white", relief="flat",
            pady=12, font=("Segoe UI", 11, "bold"),
            cursor="hand2"
        ).pack(fill="x", pady=22)

    def create_group_window(self):
        self.heading(
            "Create New Group",
            "Create a group and select its members"
        )

        try:
            members = get_all_members()

            if not members:
                messagebox.showwarning(
                    "No Members",
                    "Please add members before creating a group."
                )
                return

            form = tk.Frame(self.main, bg=CARD, padx=30, pady=20)
            form.pack(fill="both", expand=True, padx=40, pady=5)

            tk.Label(
                form, text="Group Name", bg=CARD, fg=TEXT,
                font=("Segoe UI", 10, "bold")
            ).pack(anchor="w", pady=(5, 5))

            group_name_var = tk.StringVar()

            tk.Entry(
                form, textvariable=group_name_var,
                bg="#303B5A", fg="white",
                insertbackground="white", relief="flat",
                font=("Segoe UI", 11)
            ).pack(fill="x", ipady=8)

            tk.Label(
                form, text="Created By", bg=CARD, fg=TEXT,
                font=("Segoe UI", 10, "bold")
            ).pack(anchor="w", pady=(15, 5))

            creator_var = tk.StringVar()

            creator_combo = ttk.Combobox(
                form, textvariable=creator_var,
                values=[m["name"] for m in members],
                state="readonly"
            )
            creator_combo.pack(fill="x", ipady=5)
            creator_combo.current(0)

            tk.Label(
                form, text="Select Group Members",
                bg=CARD, fg=TEXT,
                font=("Segoe UI", 11, "bold")
            ).pack(anchor="w", pady=(18, 8))

            member_area = tk.Frame(form, bg=CARD)
            member_area.pack(fill="both", expand=True)

            selected_members = {}

            for member in members:
                var = tk.BooleanVar(value=True)
                selected_members[member["member_id"]] = var

                tk.Checkbutton(
                    member_area,
                    text=member["name"] + "  (" + str(member["phone"]) + ")",
                    variable=var, bg=CARD, fg=TEXT,
                    selectcolor="#303B5A",
                    activebackground=CARD,
                    activeforeground=TEXT,
                    font=("Segoe UI", 10)
                ).pack(anchor="w", pady=3)

            def save_group():
                group_name = group_name_var.get().strip()

                if not group_name:
                    messagebox.showwarning("Warning", "Enter group name")
                    return

                creator = next(
                    (m for m in members if m["name"] == creator_var.get()),
                    None
                )

                member_ids = [
                    member_id
                    for member_id, var in selected_members.items()
                    if var.get()
                ]

                if not member_ids:
                    messagebox.showwarning(
                        "Warning", "Select at least one group member"
                    )
                    return

                if creator is None:
                    messagebox.showwarning(
                        "Warning", "Select group creator"
                    )
                    return

                if creator["member_id"] not in member_ids:
                    messagebox.showwarning(
                        "Warning",
                        "Group creator must also be selected as a member"
                    )
                    return

                try:
                    create_group(
                        group_name,
                        creator["member_id"],
                        member_ids
                    )

                    messagebox.showinfo(
                        "Success", "Group created successfully!"
                    )
                    self.show_groups()

                except Exception as e:
                    messagebox.showerror("Error", str(e))

            tk.Button(
                form, text="CREATE GROUP",
                command=save_group,
                bg=PURPLE, fg="white",
                relief="flat", pady=12,
                font=("Segoe UI", 11, "bold"),
                cursor="hand2"
            ).pack(fill="x", pady=(18, 5))

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_members(self):
        self.heading("Members", "All registered members")

        try:
            members = get_all_members()
            rows = [
                (m["member_id"], m["name"], m["phone"])
                for m in members
            ]

            self.table(
                ("id", "name", "phone"),
                ("Member ID", "Name", "Phone"),
                rows
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_groups(self):
        self.heading("Groups", "Your expense sharing groups")

        try:
            groups = get_all_groups()
            rows = [
                (g["group_id"], g["group_name"], g["created_by"])
                for g in groups
            ]

            self.table(
                ("id", "name", "creator"),
                ("Group ID", "Group Name", "Created By"),
                rows
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def add_expense_window(self):
        self.heading("Add Expense", "Enter expense details")

        try:
            groups = get_all_groups()

            if not groups:
                messagebox.showwarning("Warning", "No groups available")
                return

            group_var = tk.StringVar()
            payer_var = tk.StringVar()
            description_var = tk.StringVar()
            amount_var = tk.StringVar()

            form = tk.Frame(self.main, bg=CARD, padx=30, pady=25)
            form.pack(fill="x", padx=40, pady=10)

            tk.Label(
                form, text="Select Group", bg=CARD, fg=TEXT
            ).pack(anchor="w")

            group_combo = ttk.Combobox(
                form, textvariable=group_var,
                values=[g["group_name"] for g in groups],
                state="readonly"
            )
            group_combo.pack(fill="x", ipady=5)
            group_combo.current(0)

            tk.Label(
                form, text="Paid By", bg=CARD, fg=TEXT
            ).pack(anchor="w", pady=(12, 4))

            payer_combo = ttk.Combobox(
                form, textvariable=payer_var,
                state="readonly"
            )
            payer_combo.pack(fill="x", ipady=5)

            def update_payers(event=None):
                selected = next(
                    (g for g in groups if g["group_name"] == group_var.get()),
                    None
                )

                if selected:
                    group_members = get_group_members(selected["group_id"])
                    names = [m["name"] for m in group_members]
                    payer_combo["values"] = names

                    if names:
                        payer_combo.current(0)
                    else:
                        payer_var.set("")

            group_combo.bind("<<ComboboxSelected>>", update_payers)
            update_payers()

            for label, variable in [
                ("Description", description_var),
                ("Amount (₹)", amount_var)
            ]:
                tk.Label(
                    form, text=label, bg=CARD, fg=TEXT
                ).pack(anchor="w", pady=(10, 4))

                tk.Entry(
                    form, textvariable=variable,
                    bg="#303B5A", fg="white",
                    insertbackground="white", relief="flat"
                ).pack(fill="x", ipady=9)

            def save():
                try:
                    selected = next(
                        g for g in groups
                        if g["group_name"] == group_var.get()
                    )

                    group_members = get_group_members(selected["group_id"])

                    payer = next(
                        m for m in group_members
                        if m["name"] == payer_var.get()
                    )

                    amount = float(amount_var.get())

                    if amount <= 0:
                        raise ValueError(
                            "Amount must be greater than zero"
                        )

                    if not description_var.get().strip():
                        raise ValueError("Enter description")

                    add_expense(
                        selected["group_id"],
                        payer["member_id"],
                        description_var.get().strip(),
                        amount,
                        "equal"
                    )

                    messagebox.showinfo(
                        "Success", "Expense added successfully!"
                    )
                    self.show_dashboard()

                except Exception as e:
                    messagebox.showerror("Error", str(e))

            tk.Button(
                form, text="SAVE EXPENSE", command=save,
                bg=PURPLE, fg="white", relief="flat",
                font=("Segoe UI", 11, "bold"), pady=12
            ).pack(fill="x", pady=22)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_expenses(self):
        self.heading("Expenses", "All group expenses")

        try:
            rows = []

            for group in get_all_groups():
                for e in get_group_expenses(group["group_id"]):
                    rows.append((
                        e["expense_id"],
                        group["group_name"],
                        e["description"],
                        e["paid_by_name"],
                        f"₹{float(e['total_amount']):.2f}",
                        str(e["expense_date"])
                    ))

            self.table(
                ("id", "group", "description", "payer", "amount", "date"),
                ("ID", "Group", "Description", "Paid By", "Amount", "Date"),
                rows
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_balances(self):
        self.heading("Balances", "Who owes whom")

        try:
            rows = []

            for group in get_all_groups():
                for b in get_group_balances(group["group_id"]):
                    rows.append((
                        group["group_name"],
                        b["name"],
                        f"₹{float(b['total_paid']):.2f}",
                        f"₹{float(b['total_share']):.2f}",
                        f"₹{float(b['balance']):.2f}"
                    ))

            self.table(
                ("group", "member", "paid", "share", "balance"),
                ("Group", "Member", "Total Paid", "Total Share", "Balance"),
                rows
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def record_settlement(self):
        self.heading(
            "Record Settlement",
            "Record a payment between members"
        )

        try:
            groups = get_all_groups()

            if not groups:
                messagebox.showwarning("Warning", "No groups available")
                return

            form = tk.Frame(self.main, bg=CARD, padx=30, pady=25)
            form.pack(fill="x", padx=40, pady=10)

            group_var = tk.StringVar(value=groups[0]["group_name"])
            paid_var = tk.StringVar()
            received_var = tk.StringVar()
            amount_var = tk.StringVar()

            def make_label(text):
                tk.Label(
                    form, text=text, bg=CARD, fg=TEXT
                ).pack(anchor="w", pady=(10, 4))

            make_label("Group")

            group_combo = ttk.Combobox(
                form, textvariable=group_var,
                values=[g["group_name"] for g in groups],
                state="readonly"
            )
            group_combo.pack(fill="x", ipady=5)

            make_label("Paid By")

            paid_combo = ttk.Combobox(
                form, textvariable=paid_var,
                state="readonly"
            )
            paid_combo.pack(fill="x", ipady=5)

            make_label("Received By")

            received_combo = ttk.Combobox(
                form, textvariable=received_var,
                state="readonly"
            )
            received_combo.pack(fill="x", ipady=5)

            make_label("Amount (₹)")

            tk.Entry(
                form, textvariable=amount_var,
                bg="#303B5A", fg="white",
                insertbackground="white", relief="flat"
            ).pack(fill="x", ipady=9)

            def update_members(event=None):
                selected = next(
                    g for g in groups
                    if g["group_name"] == group_var.get()
                )

                group_members = get_group_members(selected["group_id"])
                names = [m["name"] for m in group_members]

                paid_combo["values"] = names
                received_combo["values"] = names

                if names:
                    paid_combo.current(0)
                    received_combo.current(1 if len(names) > 1 else 0)

            group_combo.bind("<<ComboboxSelected>>", update_members)
            update_members()

            def save():
                try:
                    selected = next(
                        g for g in groups
                        if g["group_name"] == group_var.get()
                    )

                    group_members = get_group_members(selected["group_id"])

                    payer = next(
                        m for m in group_members
                        if m["name"] == paid_var.get()
                    )

                    receiver = next(
                        m for m in group_members
                        if m["name"] == received_var.get()
                    )

                    amount = float(amount_var.get())

                    if amount <= 0:
                        raise ValueError("Enter a valid amount")

                    if payer["member_id"] == receiver["member_id"]:
                        raise ValueError("Choose two different members")

                    add_settlement(
                        selected["group_id"],
                        payer["member_id"],
                        receiver["member_id"],
                        amount
                    )

                    messagebox.showinfo(
                        "Success", "Settlement recorded!"
                    )
                    self.show_dashboard()

                except Exception as e:
                    messagebox.showerror("Error", str(e))

            tk.Button(
                form, text="SAVE SETTLEMENT", command=save,
                bg=GREEN, fg="white", relief="flat",
                pady=12, font=("Segoe UI", 11, "bold")
            ).pack(fill="x", pady=20)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_settlements(self):
        self.heading(
            "Settlement History",
            "All recorded settlements"
        )

        try:
            rows = []

            for group in get_all_groups():
                for s in get_group_settlements(group["group_id"]):
                    rows.append((
                        s["settlement_id"],
                        group["group_name"],
                        s["paid_by_name"],
                        s["received_by_name"],
                        f"₹{float(s['amount']):.2f}",
                        str(s["settlement_date"])
                    ))

            self.table(
                ("id", "group", "paid", "received", "amount", "date"),
                ("ID", "Group", "Paid By", "Received By", "Amount", "Date"),
                rows
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_reports(self):
        self.heading("Reports", "Group expense summary")

        try:
            rows = []

            for group in get_all_groups():
                report = get_group_report(group["group_id"])
                rows.append((group["group_name"], str(report)))

            self.table(
                ("group", "report"),
                ("Group", "Report Details"),
                rows
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    login_page = LoginWindow(root)
    root.mainloop()

