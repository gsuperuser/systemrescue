"""A dependency-free startup introduction for the live USB application."""

from pathlib import Path
import tkinter as tk

from ui.theme import Theme


class IntroView(tk.Frame):
    """Show the supplied UI image for roughly five seconds before the dashboard."""

    IMAGE_EXTENSIONS = {".png", ".gif", ".ppm", ".pgm"}
    # A five-second, one-way reveal avoids a dark frame before launch.
    FADE_IN_MS = 900
    HOLD_MS = 4100

    def __init__(self, master, on_done):
        super().__init__(master, bg=Theme.BG)
        self.on_done = on_done
        self.canvas = tk.Canvas(self, bg=Theme.BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self._image = self._load_image()
        self._image_item = None
        self._cover = None
        self._finished = False
        self.canvas.bind("<Configure>", self._layout)
        self.after(80, lambda: self._fade(0, 5, self._start_hold))

    def _load_image(self):
        ui_dir = Path(__file__).resolve().parent
        candidates = []
        for folder in (ui_dir, ui_dir / "assets"):
            if folder.exists():
                candidates.extend(sorted(path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in self.IMAGE_EXTENSIONS))
        for path in candidates:
            try:
                return tk.PhotoImage(file=str(path))
            except tk.TclError:
                continue
        return None

    def _layout(self, event=None):
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        if width < 2 or height < 2:
            return
        if self._image_item is None:
            if self._image:
                self._image_item = self.canvas.create_image(width // 2, height // 2, image=self._image)
            else:
                self.canvas.create_text(width // 2, height // 2 - 18, text="FORENSIDRIVE", fill=Theme.TEXT, font=(Theme.FONT, 30, "bold"))
                self.canvas.create_text(width // 2, height // 2 + 24, text="Storage recovery and erasure", fill=Theme.MUTED, font=(Theme.FONT, 13))
            self._cover = self.canvas.create_rectangle(0, 0, width, height, fill=Theme.BG, outline="")
        else:
            self.canvas.coords(self._image_item, width // 2, height // 2)
            if self._cover is not None:
                self.canvas.coords(self._cover, 0, 0, width, height)

    def _fade(self, step, total, done):
        if self._finished:
            return
        # Tk supports stipple but not alpha on individual canvas items. These
        # patterns provide a lightweight, dependency-free fade on the live USB.
        if step >= total:
            self.canvas.delete(self._cover)
            self._cover = None
            done()
            return
        patterns = ["", "gray75", "gray50", "gray25", "gray12"]
        self.canvas.itemconfigure(self._cover, stipple=patterns[min(len(patterns) - 1, step)])
        self.after(max(1, self.FADE_IN_MS // total), lambda: self._fade(step + 1, total, done))

    def _start_hold(self):
        self.after(self.HOLD_MS, self._finish)

    def _finish(self):
        self._finished = True
        self.on_done()
