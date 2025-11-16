# auto_watcher.py
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent
from pathlib import Path

def start_watcher(folder_path):
    from organizer import organize_folder

    folder = Path(folder_path).resolve()
    if not folder.exists():
        print("Watcher error: folder not found.")
        return

    class Handler(FileSystemEventHandler):
        def on_created(self, event):
            if isinstance(event, FileCreatedEvent) and not event.is_directory:
                time.sleep(0.5)
                print(f"[Watcher] New file detected: {event.src_path}")
                organize_folder(
                    folder_path,
                    move_files=True,
                    dry_run=False,
                    show_progress=False
                )

    observer = Observer()
    observer.schedule(Handler(), str(folder), recursive=False)
    observer.start()

    print(f"[Watcher] Watching: {folder}")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()
