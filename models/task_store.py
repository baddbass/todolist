import json
from utils.io import load_json_file, save_json_file, get_default_store_path

class TaskStore:

    def __init__(self, filename=None):
        self.filename = filename or get_default_store_path()
        self.tasks = []
        self.load()

    def load(self):
        data = load_json_file(self.filename)
        self.tasks = data if isinstance(data, list) else []

    def save(self):
        save_json_file(self.filename, self.tasks)

    def add(self, text: str):
        text = (text or "").strip()
        if not text:
            return
        self.tasks.append({"task": text, "done": False})
        self.save()

    def update(self, index: int, text=None, done=None):
        if 0 <= index < len(self.tasks):
            if text is not None:
                self.tasks[index]["task"] = text.strip()
            if done is not None:
                self.tasks[index]["done"] = bool(done)
            self.save()

    def delete(self, index: int):
        if 0 <= index < len(self.tasks):
            del self.tasks[index]
            self.save()

    def clear_completed(self):
        self.tasks = [t for t in self.tasks if not t.get("done")]
        self.save()
