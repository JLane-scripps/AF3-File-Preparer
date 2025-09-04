import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path

APP_BG = "#E6E6FA"  # Lavender
WINDOW_W, WINDOW_H = 1000, 700
PADDING = 25
HEADER_FONT = ("Segoe UI", 12, "bold")
TITLE_FONT_LARGE = ("Segoe UI", 20, "bold")
TEXT_FONT = ("Segoe UI", 11)
MONO_FONT = ("Consolas", 10)

def truncate(text: str, limit: int = 50) -> str:
    if not text:
        return ""
    return text if len(text) <= limit else text[:limit - 1] + "…"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AlphaFold 3 Document Preparer")
        self.geometry(f"{WINDOW_W}x{WINDOW_H}")
        self.minsize(800, 500)
        self.configure(bg=APP_BG)

        # State
        self.current_function = tk.StringVar(value="")
        self.output_dir = tk.StringVar(value="")

        # --- Main layout frames ---
        self.container = tk.Frame(self, bg=APP_BG)
        self.container.pack(fill="both", expand=True)

        self.container.grid_rowconfigure(1, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # Header (hidden on home)
        self.header = Header(self.container, self)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_remove()  # hide initially

        # Content area (swaps frames)
        self.content = tk.Frame(self.container, bg=APP_BG)
        self.content.grid(row=1, column=0, sticky="nsew")

        # Screens
        self.home = HomeFrame(self.content, self)
        self.func1 = Function1Frame(self.content, self)
        self.func2 = Function2Frame(self.content, self)

        # Stack all, then raise home
        for f in (self.home, self.func1, self.func2):
            f.grid(row=0, column=0, sticky="nsew")

        self.show_home()

    # Navigation
    def show_home(self):
        self.current_function.set("")
        self.output_dir.set("")
        self.header.grid_remove()
        self.home.reset()
        self.func1.reset()
        self.func2.reset()
        self.home.tkraise()
        # Restore original height if we expanded earlier
        self.geometry(f"{WINDOW_W}x{WINDOW_H}")

    def choose_function(self, name: str):
        self.current_function.set(name)
        self.header.update_labels(program_title="AlphaFold 3 Document Preparer", function_name=name)
        self.header.grid()  # show header
        if name == "Function 1":
            self.func1.tkraise()
        elif name == "Function 2":
            self.func2.tkraise()

    # Utility
    def grow_for_debug(self):
        # Increase height by ~450px to fit debug area.
        try:
            w = self.winfo_width()
            h = self.winfo_height()
            target_h = max(h, WINDOW_H + 450)
            self.geometry(f"{w}x{target_h}")
        except Exception:
            pass

class Header(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=APP_BG)
        self.app = app

        inner = tk.Frame(self, bg=APP_BG)
        inner.pack(fill="x", padx=PADDING, pady=(PADDING, 5))

        # Left: Home button
        self.home_btn = ttk.Button(inner, text="Home", command=self.app.show_home)
        self.home_btn.pack(side="left")

        # Center: Titles container
        center = tk.Frame(inner, bg=APP_BG)
        center.pack(side="top")
        self.program_label = tk.Label(center, text="AlphaFold 3 Document Preparer", font=HEADER_FONT, bg=APP_BG)
        self.function_label = tk.Label(center, text="", font=HEADER_FONT, bg=APP_BG)
        self.program_label.pack()
        self.function_label.pack()

        # Spacer right
        tk.Label(inner, text="", bg=APP_BG).pack(side="right")

    def update_labels(self, program_title: str, function_name: str):
        self.program_label.config(text=program_title)
        self.function_label.config(text=function_name)

class HomeFrame(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=APP_BG)
        self.app = app

        wrapper = tk.Frame(self, bg=APP_BG)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        title = tk.Label(wrapper, text="AlphaFold 3 Document Preparer", font=TITLE_FONT_LARGE, bg=APP_BG)
        title.pack(pady=(0, 20))

        btn_row = tk.Frame(wrapper, bg=APP_BG)
        btn_row.pack()

        f1 = ttk.Button(btn_row, text="Function 1", command=lambda: self.app.choose_function("Function 1"))
        f2 = ttk.Button(btn_row, text="Function 2", command=lambda: self.app.choose_function("Function 2"))
        f1.grid(row=0, column=0, padx=15, pady=5)
        f2.grid(row=0, column=1, padx=15, pady=5)

    def reset(self):
        pass

class BaseFunctionFrame(tk.Frame):
    """Shared helpers for Function frames."""
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=APP_BG)
        self.app = app
        self.debug_area = None

        # Outer padding frame
        self.outer = tk.Frame(self, bg=APP_BG)
        self.outer.pack(fill="both", expand=True, padx=PADDING, pady=PADDING)

        # Description
        self.description = tk.Label(self.outer,
                                    text="(Describe what this function does here.)",
                                    font=TEXT_FONT, bg=APP_BG, wraplength=900, justify="center")
        self.description.pack(pady=(0, 15))

        # Main body container
        self.body = tk.Frame(self.outer, bg=APP_BG)
        self.body.pack(fill="x")

        # Bottom area for output dir and run
        self.bottom = tk.Frame(self.outer, bg=APP_BG)
        self.bottom.pack(fill="x", pady=(15, 0))

    def ensure_debug(self):
        if self.debug_area is None:
            self.app.grow_for_debug()
            self.debug_area = ScrolledText(self.outer, height=18, font=MONO_FONT, wrap="word")
            self.debug_area.pack(fill="both", expand=True, pady=(15, 0))
            self.log_debug("Debug log initialized.")

    def log_debug(self, msg: str):
        if self.debug_area is None:
            self.ensure_debug()
        self.debug_area.insert("end", msg + "\n")
        self.debug_area.see("end")
        self.debug_area.update_idletasks()

    def reset_debug(self):
        if self.debug_area is not None:
            self.debug_area.destroy()
            self.debug_area = None

    def choose_output_dir(self, var: tk.StringVar, entry: ttk.Entry):
        path = filedialog.askdirectory()
        if path:
            var.set(path)
            entry.delete(0, "end")
            entry.insert(0, path)

class Function1Frame(BaseFunctionFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, app)

        # Row: Button1 (FASTA/TXT), Button2 (Excel), OutputDir (Entry+Browse)
        row = tk.Frame(self.body, bg=APP_BG)
        row.pack(anchor="center")

        # Column containers for even spacing
        col1 = tk.Frame(row, bg=APP_BG)
        col2 = tk.Frame(row, bg=APP_BG)
        col3 = tk.Frame(row, bg=APP_BG)
        col1.grid(row=0, column=0, padx=15, pady=5)
        col2.grid(row=0, column=1, padx=15, pady=5)
        col3.grid(row=0, column=2, padx=15, pady=5)

        # Button 1: single FASTA/TXT
        self.fasta_path = tk.StringVar(value="")
        self.btn1 = ttk.Button(col1, text="Select FASTA/TXT", command=self.pick_fasta_txt)
        self.btn1.pack()
        self.fasta_label = tk.Label(col1, text="", bg=APP_BG, font=TEXT_FONT, wraplength=250, justify="center")
        self.fasta_label.pack(pady=(8, 0))

        # Button 2: single Excel
        self.excel_path = tk.StringVar(value="")
        self.btn2 = ttk.Button(col2, text="Select Excel", command=self.pick_excel_single)
        self.btn2.pack()
        self.excel_label = tk.Label(col2, text="", bg=APP_BG, font=TEXT_FONT, wraplength=250, justify="center")
        self.excel_label.pack(pady=(8, 0))

        # Output directory: entry + Browse
        self.output_entry = ttk.Entry(col3, width=35)
        self.output_entry.pack(side="left", padx=(0, 6))
        self.output_entry.bind("<KeyRelease>", lambda e: self.on_output_entry_change())
        browse = ttk.Button(col3, text="Browse…",
                            command=lambda: self.choose_output_dir(self.app.output_dir, self.output_entry))
        browse.pack(side="left")

        # Run button (disabled initially)
        self.run_btn = ttk.Button(self.bottom, text="Run Function 1", command=self.run_function1, state="disabled")
        self.run_btn.pack(pady=(10, 0))

        # Validation hooks
        self.after(200, self._refresh_run_btn_state)

    def pick_fasta_txt(self):
        path = filedialog.askopenfilename(
            title="Select FASTA or TXT",
            filetypes=[("FASTA / TXT", "*.fasta *.fa *.faa *.txt"), ("All files", "*.*")]
        )
        if path:
            self.fasta_path.set(path)
            self.fasta_label.config(text=truncate(Path(path).name))
        # else: do nothing

        self._refresh_run_btn_state()

    def pick_excel_single(self):
        path = filedialog.askopenfilename(
            title="Select Excel file",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        if path:
            self.excel_path.set(path)
            self.excel_label.config(text=truncate(Path(path).name))

        self._refresh_run_btn_state()

    def on_output_entry_change(self):
        self.app.output_dir.set(self.output_entry.get())
        self._refresh_run_btn_state()

    def _has_all_inputs(self):
        return (
            bool(self.fasta_path.get()) and
            bool(self.excel_path.get()) and
            bool(self.app.output_dir.get())
        )

    def _refresh_run_btn_state(self):
        self.run_btn.config(state=("normal" if self._has_all_inputs() else "disabled"))
        self.after(250, self._refresh_run_btn_state)

    def run_function1(self):
        # Show debug area on run
        self.ensure_debug()
        self.log_debug("Starting Function 1…")

        fasta = self.fasta_path.get()
        excel = self.excel_path.get()
        outdir = self.app.output_dir.get()

        self.log_debug(f"FASTA/TXT: {fasta}")
        self.log_debug(f"Excel:     {excel}")
        self.log_debug(f"OutputDir: {outdir}")

        # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
        # INSERT YOUR FUNCTION 1 LOGIC HERE:
        # Example:
        # try:
        #     results = run_function1_logic(fasta_path=fasta, excel_path=excel, output_dir=outdir, logger=self.log_debug)
        #     self.log_debug(f"Done. Generated files: {results}")
        # except Exception as e:
        #     self.log_debug(f"[ERROR] {e}")
        #     messagebox.showerror("Function 1 Error", str(e))
        # <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

        self.log_debug("Function 1 finished.")

    def reset(self):
        self.fasta_path.set("")
        self.excel_path.set("")
        self.app.output_dir.set("")
        self.output_entry.delete(0, "end")
        self.fasta_label.config(text="")
        self.excel_label.config(text="")
        self.reset_debug()
        self.run_btn.config(state="disabled")

class Function2Frame(BaseFunctionFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, app)

        # Selections
        self.zip_files = []
        self.excel_files = []

        # Row (second-to-last): two centered buttons
        mid_row = tk.Frame(self.body, bg=APP_BG)
        mid_row.pack(anchor="center", pady=(0, 5))

        self.zip_btn = ttk.Button(mid_row, text="Upload ZIP files", command=self.pick_zip_multi)
        self.excel_btn = ttk.Button(mid_row, text="Upload Excel files", command=self.pick_excel_multi)
        self.zip_btn.grid(row=0, column=0, padx=15, pady=5)
        self.excel_btn.grid(row=0, column=1, padx=15, pady=5)

        # Final row: output dir + Run
        self.output_entry = ttk.Entry(self.bottom, width=55)
        self.output_entry.pack(side="left", padx=(0, 6))
        self.output_entry.bind("<KeyRelease>", lambda e: self.on_output_entry_change())
        browse = ttk.Button(self.bottom, text="Browse…",
                            command=lambda: self.choose_output_dir(self.app.output_dir, self.output_entry))
        browse.pack(side="left", padx=(0, 12))

        self.run_btn = ttk.Button(self.bottom, text="Run Function 2", command=self.run_function2, state="disabled")
        self.run_btn.pack(side="left")

        # Validation ticker
        self.after(200, self._refresh_run_btn_state)

    def pick_zip_multi(self):
        paths = filedialog.askopenfilenames(
            title="Select ZIP files",
            filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")]
        )
        if paths:
            self.zip_files = list(paths)
            self.ensure_debug()
            self.log_debug("ZIP files uploaded:")
            for p in self.zip_files:
                self.log_debug(f"  - {p}")
        self._refresh_run_btn_state()

    def pick_excel_multi(self):
        paths = filedialog.askopenfilenames(
            title="Select Excel files",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        if paths:
            self.excel_files = list(paths)
            self.ensure_debug()
            self.log_debug("Excel files uploaded:")
            for p in self.excel_files:
                self.log_debug(f"  - {p}")
        self._refresh_run_btn_state()

    def on_output_entry_change(self):
        self.app.output_dir.set(self.output_entry.get())
        self._refresh_run_btn_state()

    def _has_ready(self):
        return (bool(self.zip_files) or bool(self.excel_files)) and bool(self.app.output_dir.get())

    def _refresh_run_btn_state(self):
        self.run_btn.config(state=("normal" if self._has_ready() else "disabled"))
        self.after(250, self._refresh_run_btn_state)

    def run_function2(self):
        self.ensure_debug()
        self.log_debug("Starting Function 2…")
        outdir = self.app.output_dir.get()

        self.log_debug(f"ZIP count:   {len(self.zip_files)}")
        self.log_debug(f"Excel count: {len(self.excel_files)}")
        self.log_debug(f"OutputDir:   {outdir}")

        # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
        # INSERT YOUR FUNCTION 2 LOGIC HERE:
        # Example:
        # try:
        #     results = run_function2_logic(zip_files=self.zip_files,
        #                                   excel_files=self.excel_files,
        #                                   output_dir=outdir,
        #                                   logger=self.log_debug)
        #     self.log_debug(f"Done. Generated files: {results}")
        # except Exception as e:
        #     self.log_debug(f"[ERROR] {e}")
        #     messagebox.showerror("Function 2 Error", str(e))
        # <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

        self.log_debug("Function 2 finished.")

    def reset(self):
        self.zip_files = []
        self.excel_files = []
        self.app.output_dir.set("")
        self.output_entry.delete(0, "end")
        self.reset_debug()
        self.run_btn.config(state="disabled")

if __name__ == "__main__":
    # Optional: a consistent ttk theme
    try:
        from tkinter import ttk
        style = ttk.Style()
        # Use default or 'clam' on some platforms
        style.theme_use(style.theme_use())
    except Exception:
        pass

    app = App()
    app.mainloop()
