import tkinter as tk
from tkinter import ttk


class HisaabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hisaab - Group Expense Splitter")
        self.root.geometry("900x600")
        self.root.resizable(False, False)

        title = tk.Label(
            root,
            text="HISAAB",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=20)

        subtitle = tk.Label(
            root,
            text="Group Expense Splitter",
            font=("Arial", 14)
        )
        subtitle.pack()

        main_frame = ttk.Frame(root, padding=30)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(
            main_frame,
            text="Welcome to Hisaab!",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        ttk.Label(
            main_frame,
            text="Manage group expenses and split bills easily.",
            font=("Arial", 12)
        ).pack(pady=10)

        ttk.Button(
            main_frame,
            text="Members"
        ).pack(pady=10)

        ttk.Button(
            main_frame,
            text="Groups"
        ).pack(pady=10)

        ttk.Button(
            main_frame,
            text="Expenses"
        ).pack(pady=10)

        ttk.Button(
            main_frame,
            text="Reports"
        ).pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = HisaabApp(root)
    root.mainloop()