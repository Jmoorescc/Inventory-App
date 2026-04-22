import customtkinter as ctk
from tkinter import messagebox
from models import create_tag, get_tags, create_item


class NewTagDialog(ctk.CTkToplevel):
    def __init__(self, parent, title="Add Tag"):
        super().__init__(parent)
        self.title(title)
        self.minsize(350, 180)
        self.geometry("350x180")
        self.resizable(True, True)
        self.result = None

        self._build_ui()
        self.grab_set()

    def _build_ui(self):
        frame = ctk.CTkFrame(self)
        frame.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(frame, text="Tag name:", font=("Segoe UI", 14)).pack(anchor="w", pady=(0, 4))
        self.entry = ctk.CTkEntry(frame, width=220)
        self.entry.pack(pady=(0, 12))

        ctk.CTkButton(frame, text="Create Tag", command=self._submit).pack(pady=10)

    def _submit(self):
        name = self.entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Tag name cannot be empty.")
            return

        try:
            tag = create_tag(name)
            self.result = tag
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Could not create tag: {e}")


class NewItemDialog(ctk.CTkToplevel):
    def __init__(self, parent, title="Add Item"):
        super().__init__(parent)
        self.title(title)
        self.minsize(420, 420)
        self.geometry("420x420")
        self.resizable(True, True)
        self.result = None

        self._build_ui()
        self.grab_set()

    def _build_ui(self):
        frame = ctk.CTkFrame(self)
        frame.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(frame, text="Name:", font=("Segoe UI", 14)).pack(anchor="w", pady=(0, 4))
        self.name_entry = ctk.CTkEntry(frame, width=250)
        self.name_entry.pack(pady=(0, 12))

        ctk.CTkLabel(frame, text="Month (1-12):", font=("Segoe UI", 14)).pack(anchor="w", pady=(0, 4))
        self.month_entry = ctk.CTkEntry(frame, width=250)
        self.month_entry.pack(pady=(0, 12))

        ctk.CTkLabel(frame, text="Year (e.g. 2024):", font=("Segoe UI", 14)).pack(anchor="w", pady=(0, 4))
        self.year_entry = ctk.CTkEntry(frame, width=250)
        self.year_entry.pack(pady=(0, 12))

        ctk.CTkLabel(frame, text="Tag:", font=("Segoe UI", 14)).pack(anchor="w", pady=(0, 4))
        self.tag_var = ctk.StringVar()
        self.tag_combo = ctk.CTkComboBox(frame, variable=self.tag_var)
        self._load_tags()
        self.tag_combo.pack(pady=(0, 12))

        ctk.CTkButton(frame, text="Create Item", command=self._submit).pack(pady=15)

    def _load_tags(self):
        self.tags = get_tags()
        names = ["(None)"] + [t.name for t in self.tags]
        self.tag_combo.configure(values=names)
        self.tag_combo.set("(None)")

    def _submit(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Name is required.")
            return

        try:
            month = int(self.month_entry.get())
            year = int(self.year_entry.get())
            if not (1 <= month <= 12):
                raise ValueError("Month out of range")
        except Exception:
            messagebox.showerror("Error", "Invalid month/year.")
            return

        tag_name = self.tag_var.get()
        tag_id = None
        if tag_name != "(None)":
            for t in self.tags:
                if t.name == tag_name:
                    tag_id = t.id
                    break

        try:
            item = create_item(name=name, month=month, year=year, tag_id=tag_id)
            self.result = item
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Could not create item: {e}")
