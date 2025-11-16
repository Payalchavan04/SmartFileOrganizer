# organizer.py
import os
import shutil
import json
import logging
import threading
from pathlib import Path
from datetime import datetime

# GUI imports
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# CLI progress bar
from tqdm import tqdm

CONFIG_FILE = "config.json"
UNDO_FILE = "undo_history.json"
LOG_FILE = "organizer.log"


# ---------------- LOGGING ----------------
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
# ------------------------------------------


# ---------------- HELPERS -----------------
def load_config():
    p = Path(CONFIG_FILE)
    if not p.exists():
        raise FileNotFoundError("config.json not found.")
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def read_undo():
    p = Path(UNDO_FILE)
    if not p.exists():
        p.write_text("[]")
    return json.loads(p.read_text())


def write_undo(history):
    with open(UNDO_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def save_undo(moves):
    history = read_undo()
    entry = {
        "timestamp": datetime.now().isoformat(),
        "moves": [{"from": a, "to": b} for a, b in moves]
    }
    history.append(entry)
    write_undo(history)


def undo_last():
    history = read_undo()
    if not history:
        return False, "No undo history available."

    last = history.pop()

    for move in reversed(last["moves"]):
        src = Path(move["to"])
        dest = Path(move["from"])
        try:
            if src.exists():
                if not dest.parent.exists():
                    dest.parent.mkdir(parents=True)
                shutil.move(str(src), str(dest))
                logging.info(f"Undo: {src} -> {dest}")
        except Exception as e:
            logging.error("Undo failed: " + str(e))

    write_undo(history)
    return True, "Undo successful."
# -------------------------------------------


# ------------ CORE ORGANIZER ---------------
def categorize(extension, mapping):
    ext = extension.lower().lstrip(".")
    for category, ext_list in mapping.items():
        if ext in ext_list:
            return category
    return "Others"


def make_unique(dest: Path):
    if not dest.exists():
        return dest
    counter = 1
    while True:
        new = dest.with_name(f"{dest.stem}({counter}){dest.suffix}")
        if not new.exists():
            return new
        counter += 1


def organize_folder(folder_path, move_files=True, dry_run=False, show_progress=True):
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError("Folder does not exist.")

    ext_map = load_config()
    files = [f for f in folder.iterdir() if f.is_file()]
    iterator = tqdm(files, desc="Organizing") if show_progress else files

    moved = []

    for file in iterator:
        category = categorize(file.suffix, ext_map)
        dest_dir = folder / category
        dest_dir.mkdir(exist_ok=True)

        new_path = make_unique(dest_dir / file.name)

        if dry_run:
            continue

        if move_files:
            shutil.move(str(file), str(new_path))
        else:
            shutil.copy2(str(file), str(new_path))

        moved.append((str(file), str(new_path)))
        logging.info(f"Moved {file} -> {new_path}")

    if moved and not dry_run:
        save_undo(moved)

    return moved
# -------------------------------------------


# ---------------- GUI APP ------------------
class OrganizerGUI:
    def __init__(self, root):
        self.root = root
        root.title("Smart File Organizer")
        root.geometry("600x380")
        root.resizable(False, False)

        self.folder = tk.StringVar()
        self.mode = tk.StringVar(value="move")
        self.dry_run = tk.BooleanVar()

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill='both', expand=True)

        ttk.Label(frame, text="Folder:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.folder, width=55).grid(row=1, column=0, columnspan=2)
        ttk.Button(frame, text="Browse", command=self.choose_folder).grid(row=1, column=2)

        ttk.Radiobutton(frame, text="Move files", value="move", variable=self.mode).grid(row=2, column=0, sticky="w")
        ttk.Radiobutton(frame, text="Copy files", value="copy", variable=self.mode).grid(row=2, column=1, sticky="w")
        ttk.Checkbutton(frame, text="Dry Run", variable=self.dry_run).grid(row=3, column=0, sticky="w")

        ttk.Button(frame, text="Organize Now", command=self.run_organize).grid(row=4, column=0, pady=10)
        ttk.Button(frame, text="Undo Last", command=self.run_undo).grid(row=4, column=1)
        ttk.Button(frame, text="Start Watcher", command=self.run_watcher).grid(row=4, column=2)

        self.output = tk.Text(frame, width=70, height=10)
        self.output.grid(row=5, column=0, columnspan=3)

    def log(self, text):
        self.output.insert("end", text + "\n")
        self.output.see("end")

    def choose_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.folder.set(path)
            self.log("Selected folder: " + path)

    def run_organize(self):
        path = self.folder.get().strip()
        if not path:
            messagebox.showwarning("Error", "Select a folder first.")
            return

        move_files = (self.mode.get() == "move")
        dry = self.dry_run.get()

        def task():
            self.log("Organizing...")
            moved = organize_folder(path, move_files, dry, show_progress=False)
            self.log(f"Completed. Files moved: {len(moved)}")

        threading.Thread(target=task, daemon=True).start()

    def run_undo(self):
        ok, msg = undo_last()
        self.log(msg)
        if ok:
            messagebox.showinfo("Undo", msg)
        else:
            messagebox.showwarning("Undo", msg)

    def run_watcher(self):
        self.log("Starting Watcher...")
        from auto_watcher import start_watcher
        threading.Thread(target=start_watcher, args=(self.folder.get(),), daemon=True).start()


# --------------- CLI MODE ------------------
def run_cli():
    folder = input("Enter folder: ")
    organize_folder(folder)


# --------------- MAIN -----------------------
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = OrganizerGUI(root)
        root.mainloop()
    except:
        run_cli()
