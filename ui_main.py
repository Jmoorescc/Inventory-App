import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
from models import get_items, update_item_status, delete_item, get_tags
from ui_dialogs import NewItemDialog, NewTagDialog
from backup_export import backup_database, export_to_excel
from sync import sync_to_folder, sync_from_folder

# ---------------------------------------------------------
# 1. Load a stable built‑in theme
# ---------------------------------------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ---------------------------------------------------------
# 2. Apply warm dark‑mode overrides
# ---------------------------------------------------------
theme = ctk.ThemeManager.theme

theme["CTk"]["fg_color"] = ["#1E1B18", "#1E1B18"]
theme["CTk"]["text_color"] = ["#F5EDE0", "#F5EDE0"]

theme["CTkFrame"]["fg_color"] = ["#2A2522", "#2A2522"]

theme["CTkButton"]["fg_color"] = ["#B45309", "#B45309"]
theme["CTkButton"]["hover_color"] = ["#D97706", "#D97706"]
theme["CTkButton"]["text_color"] = ["#F5EDE0", "#F5EDE0"]

theme["CTkEntry"]["fg_color"] = ["#2A2522", "#2A2522"]
theme["CTkEntry"]["border_color"] = ["#B45309", "#B45309"]
theme["CTkEntry"]["text_color"] = ["#F5EDE0", "#F5EDE0"]

theme["CTkLabel"]["text_color"] = ["#F5EDE0", "#F5EDE0"]


# ---------------------------------------------------------
# Inventory App
# ---------------------------------------------------------
class InventoryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Inventory Manager")

        # Start maximized
        self.after(10, lambda: self.state("zoomed"))

        # Allow resizing
        self.resizable(True, True)

        # Configure root grid
        self.grid_rowconfigure(3, weight=1)   # table expands
        self.grid_columnconfigure(0, weight=1)

        self._create_widgets()
        self._load_items()

    # -----------------------------------------------------
    # UI Layout (GRID VERSION)
    # -----------------------------------------------------
    def _create_widgets(self):

        # Header
        header = ctk.CTkLabel(
            self,
            text="Inventory Manager",
            font=("Segoe UI", 28, "bold")
        )
        header.grid(row=0, column=0, pady=(15, 10))

        # Toolbar
        toolbar = ctk.CTkFrame(self)
        toolbar.grid(row=1, column=0, sticky="ew", padx=15, pady=10)
        toolbar.grid_columnconfigure((0,1,2,3,4,5,6,7,8), weight=1)

        ctk.CTkButton(toolbar, text="Add Item", command=self.add_item).grid(row=0, column=0, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Add Tag", command=self.add_tag).grid(row=0, column=1, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Mark In Storage",
                      command=lambda: self.set_status("IN_STORAGE")).grid(row=0, column=2, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Mark Removed",
                      command=lambda: self.set_status("REMOVED")).grid(row=0, column=3, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Delete Item", command=self.delete_item).grid(row=0, column=4, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Backup", command=self.backup).grid(row=0, column=5, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Export Excel", command=self.export_excel).grid(row=0, column=6, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Sync To Folder", command=self.sync_to_folder).grid(row=0, column=7, padx=4, pady=6)
        ctk.CTkButton(toolbar, text="Sync From Folder", command=self.sync_from_folder).grid(row=0, column=8, padx=4, pady=6)

        # Sort Row
        sort_frame = ctk.CTkFrame(self)
        sort_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=(0, 10))
        sort_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(sort_frame, text="Sort by:", font=("Segoe UI", 14)).grid(row=0, column=0, padx=5)

        self.sort_var = ctk.StringVar(value="name")
        sort_combo = ctk.CTkComboBox(
            sort_frame,
            variable=self.sort_var,
            values=["name", "tag", "date", "status"],
            command=lambda _: self._load_items()
        )
        sort_combo.grid(row=0, column=1, sticky="w", padx=5)

        # Table Frame
        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=3, column=0, sticky="nsew", padx=15, pady=10)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Scrollable container
        self.tree_container = ctk.CTkScrollableFrame(table_frame)
        self.tree_container.grid(row=0, column=0, sticky="nsew")
        self.tree_container.grid_rowconfigure(0, weight=1)
        self.tree_container.grid_columnconfigure(0, weight=1)

        # Treeview
        self.tree = ttk.Treeview(
            self.tree_container,
            columns=("name", "date", "tag", "status"),
            show="headings"
        )
        self.tree.grid(row=0, column=0, sticky="nsew")

        self.tree.heading("name", text="Name")
        self.tree.heading("date", text="Date Acquired")
        self.tree.heading("tag", text="Tag")
        self.tree.heading("status", text="Status")

    # -----------------------------------------------------
    # Data Loading
    # -----------------------------------------------------
    def _load_items(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        items = get_items(order_by=self.sort_var.get())
        tags = {t.id: t.name for t in get_tags()}

        for item in items:
            tag_name = tags.get(item.tag_id, "") if item.tag_id else ""
            date_str = f"{item.date_acquired_month:02d}/{item.date_acquired_year}"
            status_str = "In Storage" if item.status == "IN_STORAGE" else "Removed"

            self.tree.insert("", "end", iid=str(item.id),
                             values=(item.name, date_str, tag_name, status_str))

    # -----------------------------------------------------
    # Actions
    # -----------------------------------------------------
    def _get_selected_item_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return int(sel[0])

    def add_item(self):
        dialog = NewItemDialog(self)
        if dialog.result:
            self._load_items()

    def add_tag(self):
        dialog = NewTagDialog(self)
        if dialog.result:
            messagebox.showinfo("Tag created", f"Tag '{dialog.result.name}' created.")

    def set_status(self, status: str):
        item_id = self._get_selected_item_id()
        if not item_id:
            messagebox.showwarning("No selection", "Select an item first.")
            return
        update_item_status(item_id, status)
        self._load_items()

    def delete_item(self):
        item_id = self._get_selected_item_id()
        if not item_id:
            messagebox.showwarning("No selection", "Select an item first.")
            return
        if messagebox.askyesno("Confirm", "Delete this item permanently?"):
            delete_item(item_id)
            self._load_items()

    def backup(self):
        folder = filedialog.askdirectory(title="Select backup folder")
        if not folder:
            return
        backup_path = backup_database(folder)
        messagebox.showinfo("Backup created", f"Backup saved to:\n{backup_path}")

    def export_excel(self):
        file_path = filedialog.asksaveasfilename(
            title="Export to Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )
        if not file_path:
            return
        export_to_excel(file_path)
        messagebox.showinfo("Export complete", "Inventory exported to Excel.")

    def sync_to_folder(self):
        folder = filedialog.askdirectory(title="Select sync folder")
        if not folder:
            return
        sync_to_folder(folder)
        messagebox.showinfo("Sync", "Database copied to sync folder.")

    def sync_from_folder(self):
        folder = filedialog.askdirectory(title="Select sync folder")
        if not folder:
            return
        sync_from_folder(folder)
        self._load_items()
        messagebox.showinfo("Sync", "Database loaded from sync folder.")
