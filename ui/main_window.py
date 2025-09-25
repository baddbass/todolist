import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog

from models.task_store import TaskStore

class ToDoGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("To-Do List Manager")
        self.geometry("700x470")
        self.minsize(560, 380)

        self.store = TaskStore()
        self.filter_var = tk.StringVar()
        self.entry_var = tk.StringVar()

        self._build_style()
        self._build_menu()
        self._build_toolbar()
        self._build_tree()
        self._bind_keys()
        self.refresh()

    # ----- UI construction -----
    def _build_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("Toolbar.TButton", padding=(10, 6))
        style.configure("Treeview", rowheight=26)
        style.map("Treeview",
                  background=[("selected", "#eceff1")],
                  foreground=[("selected", "#000")])

    def _build_menu(self):
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Open…", command=self.open_store, accelerator="Ctrl+O")
        file_menu.add_command(label="Save As…", command=self.save_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)

        task_menu = tk.Menu(menubar, tearoff=False)
        task_menu.add_command(label="Add Task", command=self.add_task, accelerator="Ctrl+N")
        task_menu.add_command(label="Edit Task", command=self.edit_task, accelerator="Enter")
        task_menu.add_command(label="Toggle Done", command=self.toggle_done, accelerator="Space")
        task_menu.add_command(label="Delete Task", command=self.delete_task, accelerator="Del")
        task_menu.add_separator()
        task_menu.add_command(label="Clear Completed", command=self.clear_completed, accelerator="Ctrl+K")
        menubar.add_cascade(label="Tasks", menu=task_menu)

        self.config(menu=menubar)

    def _build_toolbar(self):
        bar = ttk.Frame(self, padding=(8, 6))
        bar.pack(fill="x")

        entry = ttk.Entry(bar, textvariable=self.entry_var)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        entry.bind("<Return>", lambda e: self.add_task())

        ttk.Button(bar, text="Add", style="Toolbar.TButton", command=self.add_task).pack(side="left", padx=2)
        ttk.Button(bar, text="Edit", style="Toolbar.TButton", command=self.edit_task).pack(side="left", padx=2)
        ttk.Button(bar, text="Toggle", style="Toolbar.TButton", command=self.toggle_done).pack(side="left", padx=2)
        ttk.Button(bar, text="Delete", style="Toolbar.TButton", command=self.delete_task).pack(side="left", padx=2)

        ttk.Label(bar, text="Filter:").pack(side="left", padx=(12, 4))
        filt = ttk.Entry(bar, textvariable=self.filter_var, width=18)
        filt.pack(side="left")
        filt.bind("<KeyRelease>", lambda e: self.refresh())

    def _build_tree(self):
        columns = ("task", "status")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("task", text="Task")
        self.tree.heading("status", text="Status")
        self.tree.column("task", width=480, anchor="w")
        self.tree.column("status", width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.tree.bind("<Double-1>", lambda e: self.edit_task())
        self.tree.bind("<space>", lambda e: self.toggle_done())

    def _bind_keys(self):
        self.bind("<Control-n>", lambda e: self.add_task())
        self.bind("<Control-o>", lambda e: self.open_store())
        self.bind("<Control-Shift-s>", lambda e: self.save_as())
        self.bind("<Delete>", lambda e: self.delete_task())
        self.bind("<Return>", lambda e: self.edit_task())
        self.bind("<space>", lambda e: self.toggle_done())
        self.bind("<Control-k>", lambda e: self.clear_completed())
        self.bind("<Control-q>", lambda e: self.quit())

    # ----- helpers -----
    def _selected_index(self):
        sel = self.tree.selection()
        if not sel:
            return None
        iid = sel[0]
        # We store the source index in the "text" field (tree column #0)
        value = self.tree.item(iid, "text")
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    def _matches_filter(self, text: str):
        q = self.filter_var.get().strip().lower()
        return q in text.lower()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for idx, t in enumerate(self.store.tasks):
            if not self._matches_filter(t["task"]):
                continue
            status = "✔ Done" if t["done"] else "• Pending"
            tag = "done" if t["done"] else "pending"
            iid = self.tree.insert("", "end", values=(t["task"], status), tags=(tag,))
            # store original index (hidden) for mapping selection -> store index
            self.tree.item(iid, text=str(idx))

        self.tree.tag_configure("done", foreground="#2e7d32")
        self.tree.tag_configure("pending", foreground="#c62828")

    # ----- actions -----
    def add_task(self):
        text = self.entry_var.get().strip()
        if not text:
            text = simpledialog.askstring("Add Task", "Task description:")
            if text is None:
                return
            text = text.strip()
        if not text:
            return
        self.store.add(text)
        self.entry_var.set("")
        self.refresh()

    def edit_task(self):
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Edit Task", "Select a task to edit.")
            return
        current = self.store.tasks[idx]["task"]
        new_text = simpledialog.askstring("Edit Task", "Update description:", initialvalue=current)
        if new_text is None:
            return
        new_text = new_text.strip()
        if new_text:
            self.store.update(idx, text=new_text)
            self.refresh()

    def toggle_done(self):
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Toggle Done", "Select a task to toggle.")
            return
        done = self.store.tasks[idx]["done"]
        self.store.update(idx, done=not done)
        self.refresh()

    def delete_task(self):
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Delete Task", "Select a task to delete.")
            return
        task = self.store.tasks[idx]["task"]
        if messagebox.askyesno("Delete Task", f"Delete this task?\n\n{task}"):
            self.store.delete(idx)
            self.refresh()

    def clear_completed(self):
        if messagebox.askyesno("Clear Completed", "Remove all completed tasks?"):
            self.store.clear_completed()
            self.refresh()

    # ----- file ops -----
    def open_store(self):
        path = filedialog.askopenfilename(
            title="Open tasks file",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not path:
            return
        # swap the underlying store file and reload
        self.store.filename = path
        self.store.load()
        self.refresh()

    def save_as(self):
        path = filedialog.asksaveasfilename(
            title="Save tasks as…",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")]
        )
        if not path:
            return
        self.store.filename = path
        self.store.save()
        messagebox.showinfo("Saved", f"Saved to:\n{path}")
