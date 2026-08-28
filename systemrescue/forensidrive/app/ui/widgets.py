"""Reusable Tk widgets."""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from models.drive import Drive
from ui.theme import Theme


class ScrollBody(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.canvas = tk.Canvas(self, bg=Theme.BG, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas)
        self.inner.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self._window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.bind("<Configure>", self._stretch)
        # Each screen owns one scrolling body. Replacing the binding keeps the
        # wheel responsive over cards and buttons without stacking handlers.
        self.canvas.bind_all("<MouseWheel>", self._on_wheel)
        self.canvas.bind_all("<Button-4>", self._on_wheel)
        self.canvas.bind_all("<Button-5>", self._on_wheel)

    def _stretch(self, event):
        self.canvas.itemconfigure(self._window, width=event.width)

    def _on_wheel(self, event):
        if getattr(event, "num", None) == 4:
            amount = -1
        elif getattr(event, "num", None) == 5:
            amount = 1
        else:
            amount = -1 * int(event.delta / 120) if event.delta else 0
        if amount:
            self.canvas.yview_scroll(amount, "units")


class PrimaryButton(tk.Button):
    def __init__(self, master, text, command=None, danger=False, **kwargs):
        bg = Theme.ACCENT_DANGER if danger else Theme.ACCENT
        self._base_bg = bg
        self._hover_bg = Theme.ACCENT_DANGER if danger else Theme.ACCENT_HOVER
        super().__init__(
            master,
            text=text,
            command=command,
            bg=bg,
            fg="#ffffff",
            activebackground=bg,
            activeforeground="#ffffff",
            relief="flat",
            font=(Theme.FONT, Theme.BUTTON_SIZE, "bold"),
            padx=18,
            pady=14,
            cursor="hand2",
            **kwargs
        )
        self.bind("<Enter>", lambda _event: self.configure(bg=self._hover_bg, activebackground=self._hover_bg))
        self.bind("<Leave>", lambda _event: self.configure(bg=self._base_bg, activebackground=self._base_bg))


class GhostButton(tk.Button):
    def __init__(self, master, text, command=None, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            bg=Theme.SURFACE_ALT,
            fg=Theme.TEXT,
            activebackground=Theme.BORDER,
            activeforeground=Theme.TEXT,
            relief="flat",
            font=(Theme.FONT, Theme.FONT_SIZE),
            padx=14,
            pady=10,
            cursor="hand2",
            **kwargs
        )
        self.bind("<Enter>", lambda _event: self.configure(bg=Theme.SURFACE_HOVER, activebackground=Theme.SURFACE_HOVER))
        self.bind("<Leave>", lambda _event: self.configure(bg=Theme.SURFACE_ALT, activebackground=Theme.BORDER))


class ActionIcon(tk.Canvas):
    """Small dependency-free line icons for the action dashboard."""

    def __init__(self, master, kind, danger=False):
        color = Theme.ACCENT_DANGER if danger else Theme.ACCENT
        super().__init__(master, width=132, height=126, bg=Theme.SURFACE_ALT, highlightthickness=1, highlightbackground=Theme.BORDER)
        if kind == "recover":
            self.create_line(38, 74, 38, 43, 56, 43, 64, 51, 94, 51, 94, 84, 38, 84, 38, 74, fill=color, width=4, joinstyle="round")
        elif kind == "inspect":
            self.create_oval(39, 36, 93, 90, outline=color, width=4)
            self.create_line(66, 36, 66, 63, 93, 63, fill=color, width=4)
        elif kind == "info":
            self.create_oval(39, 34, 93, 88, outline=color, width=4)
            self.create_text(66, 62, text="i", fill=color, font=(Theme.FONT, 41, "bold"))
        else:
            self.create_rectangle(51, 49, 81, 87, outline=color, width=4)
            self.create_line(47, 49, 85, 49, fill=color, width=4)
            self.create_line(57, 43, 75, 43, 75, 49, 57, 49, 57, 43, fill=color, width=3)
            self.create_line(60, 58, 60, 78, fill=color, width=3)
            self.create_line(72, 58, 72, 78, fill=color, width=3)


class ActionCard(tk.Frame):
    """A dashboard tile with the visual hierarchy of the supplied reference."""

    def __init__(self, master, title, summary, action_text, command, icon, danger=False):
        border = Theme.ACCENT_DANGER if danger else Theme.BORDER
        super().__init__(master, bg=Theme.SURFACE, highlightthickness=1, highlightbackground=border)
        self._border = border
        self._danger = danger
        self.icon = ActionIcon(self, icon, danger=danger)
        self.icon.pack(side="left", padx=(42, 28), pady=40)
        self._text = tk.Frame(self, bg=Theme.SURFACE)
        self._text.pack(side="left", fill="both", expand=True, padx=(0, 20), pady=38)
        self.title = tk.Label(self._text, text=title, bg=Theme.SURFACE, fg=Theme.TEXT, font=(Theme.FONT, 18, "bold"), anchor="w")
        self.title.pack(fill="x")
        self.summary = tk.Label(self._text, text=summary, bg=Theme.SURFACE, fg=Theme.MUTED, font=(Theme.FONT, 12), wraplength=300, justify="left", anchor="w")
        self.summary.pack(fill="x", pady=(8, 22))
        self.button = PrimaryButton(self._text, action_text + "  →", command=command, danger=danger)
        self.button.pack(anchor="w")
        for widget in (self, self.icon, self._text, self.title, self.summary):
            widget.bind("<Enter>", self._hover)
            widget.bind("<Leave>", self._leave)
            widget.bind("<Button-1>", lambda _event: command())

    def _hover(self, _event=None):
        self.configure(bg=Theme.SURFACE_HOVER, highlightbackground=Theme.ACCENT_DANGER if self._danger else Theme.ACCENT)
        self._text.configure(bg=Theme.SURFACE_HOVER)
        for widget in (self.title, self.summary):
            widget.configure(bg=Theme.SURFACE_HOVER)

    def _leave(self, _event=None):
        self.configure(bg=Theme.SURFACE, highlightbackground=self._border)
        self._text.configure(bg=Theme.SURFACE)
        for widget in (self.title, self.summary):
            widget.configure(bg=Theme.SURFACE)


class DriveCard(tk.Frame):
    def __init__(self, master, drive: Drive, on_select: Optional[Callable[[Drive], None]] = None, selected=False):
        super().__init__(master, bg=Theme.SURFACE, highlightthickness=2, highlightbackground=Theme.ACCENT if selected else Theme.BORDER)
        self.drive = drive
        title = tk.Label(self, text=drive.display_title(), bg=Theme.SURFACE, fg=Theme.TEXT, font=(Theme.FONT, 16, "bold"), anchor="w")
        title.pack(fill="x", padx=16, pady=(12, 2))
        subtitle = "%s    %s" % (drive.size_label, drive.path)
        tk.Label(self, text=subtitle, bg=Theme.SURFACE, fg=Theme.MUTED, font=(Theme.FONT, Theme.FONT_SIZE), anchor="w").pack(fill="x", padx=16)
        tk.Label(self, text=drive.friendly_kind(), bg=Theme.SURFACE, fg=Theme.MUTED, font=(Theme.FONT, 11), anchor="w").pack(fill="x", padx=16, pady=(0, 12))
        if on_select:
            for widget in (self, title):
                widget.bind("<Button-1>", lambda _e, d=drive: on_select(d))


class TechnicalDetails(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=Theme.BG)
        self._open = False
        self.toggle = GhostButton(self, "Technical details", command=self._toggle)
        self.toggle.pack(anchor="w")
        self.body = tk.Text(
            self,
            height=10,
            wrap="word",
            bg=Theme.SURFACE,
            fg=Theme.MUTED,
            insertbackground=Theme.TEXT,
            relief="flat",
            state="disabled",
        )

    def _toggle(self):
        self._open = not self._open
        if self._open:
            self.body.pack(fill="both", expand=True, pady=(8, 0))
        else:
            self.body.pack_forget()

    def set_text(self, text: str):
        self.body.configure(state="normal")
        self.body.delete("1.0", "end")
        self.body.insert("1.0", text or "No technical details.")
        self.body.configure(state="disabled")

    def append_line(self, line: str):
        self.body.configure(state="normal")
        self.body.insert("end", line + "\n")
        self.body.see("end")
        self.body.configure(state="disabled")
