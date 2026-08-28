"""Primary ForensiDrive window."""

import tkinter as tk

from core.system import APP_NAME, APP_VERSION
from modules.dashboard.dashboard import DashboardView
from modules.erasure.erasure import ErasureView
from modules.inspection.inspection import InspectionView
from modules.recovery.recovery import RecoveryView
from ui.navigation import Navigation
from ui.intro import IntroView
from ui.theme import Theme, apply


class AppWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("%s %s" % (APP_NAME, APP_VERSION))
        self.root.minsize(960, 640)
        apply(self.root)
        self._go_fullscreen()

        IntroView(self.root, self._build_shell).pack(fill="both", expand=True)

        self.root.bind("<Escape>", self._maybe_exit_fullscreen)

    def _build_shell(self):
        for child in self.root.winfo_children():
            child.destroy()
        shell = tk.Frame(self.root, bg=Theme.BG)
        shell.pack(fill="both", expand=True)

        header = tk.Frame(shell, bg=Theme.BG, highlightthickness=1, highlightbackground=Theme.BORDER)
        header.pack(fill="x")
        brand = tk.Frame(header, bg=Theme.BG)
        brand.pack(side="left", padx=46, pady=26)
        title = tk.Frame(brand, bg=Theme.BG)
        title.pack(anchor="w")
        tk.Label(title, text="Forensi", bg=Theme.BG, fg=Theme.TEXT, font=(Theme.FONT, 25, "bold")).pack(side="left")
        tk.Label(title, text="Drive", bg=Theme.BG, fg=Theme.ACCENT, font=(Theme.FONT, 25, "bold")).pack(side="left")
        tk.Label(brand, text="STORAGE & RECOVERY WORKSPACE", bg=Theme.BG, fg=Theme.MUTED, font=(Theme.FONT, 10, "bold")).pack(anchor="w", pady=(3, 0))

        # Keep navigation deliberately simple in the live environment. This
        # remains available on every recovery, erasure, and inspection screen.
        self._home_btn = tk.Button(
            header, text="Home", command=self.show_dashboard,
            bg=Theme.SURFACE_ALT, fg=Theme.TEXT,
            activebackground=Theme.SURFACE_HOVER, activeforeground=Theme.TEXT,
            relief="flat", font=(Theme.FONT, 12, "bold"), padx=18, pady=9, cursor="hand2",
        )
        self._home_btn.pack(side="right", padx=46, pady=31)

        body = tk.Frame(shell, bg=Theme.BG)
        body.pack(fill="both", expand=True, padx=46, pady=(48, 26))
        self.nav = Navigation(body)
        self.nav.register("dashboard", lambda parent: DashboardView(parent, self))
        self.nav.register("inspection", lambda parent, **kw: InspectionView(parent, self, **kw))
        self.nav.register("recovery", lambda parent, **kw: RecoveryView(parent, self, **kw))
        self.nav.register("erasure", lambda parent, **kw: ErasureView(parent, self, **kw))
        self.show_dashboard()

        footer = tk.Frame(shell, bg=Theme.BG, highlightthickness=1, highlightbackground=Theme.BORDER)
        footer.pack(fill="x", side="bottom", before=body)
        left = tk.Frame(footer, bg=Theme.BG)
        left.pack(side="left", padx=46, pady=30)
        tk.Label(left, text="▣", bg=Theme.BG, fg=Theme.ACCENT, font=(Theme.FONT, 19, "bold")).pack(side="left", padx=(0, 16))
        tk.Label(left, text="Live USB Environment", bg=Theme.BG, fg=Theme.MUTED, font=(Theme.FONT, 12, "bold")).pack(side="left")
        tk.Label(left, text="  │  ", bg=Theme.BG, fg=Theme.BORDER, font=(Theme.FONT, 15)).pack(side="left", padx=20)
        tk.Label(left, text="●", bg=Theme.BG, fg=Theme.ACCENT, font=(Theme.FONT, 15)).pack(side="left", padx=(0, 12))
        tk.Label(left, text="System Ready", bg=Theme.BG, fg=Theme.MUTED, font=(Theme.FONT, 12)).pack(side="left")
        tk.Label(left, text="  │  ", bg=Theme.BG, fg=Theme.BORDER, font=(Theme.FONT, 15)).pack(side="left", padx=20)
        tk.Label(left, text="ForensiDrive  v%s" % APP_VERSION, bg=Theme.BG, fg=Theme.MUTED, font=(Theme.FONT, 12)).pack(side="left")
        shutdown = tk.Button(footer, text="⏻  Shutdown", command=self.root.destroy, bg="#31191d", fg="#ff6a6a", activebackground=Theme.ACCENT_DANGER, activeforeground=Theme.TEXT, relief="solid", bd=1, highlightthickness=0, highlightbackground=Theme.ACCENT_DANGER, font=(Theme.FONT, 12, "bold"), padx=20, pady=10, cursor="hand2")
        shutdown.pack(side="right", padx=46, pady=22)


    def _go_fullscreen(self) -> None:
        try:
            self.root.attributes("-fullscreen", True)
        except tk.TclError:
            try:
                self.root.state("zoomed")
            except tk.TclError:
                self.root.geometry("1200x800")

    def _maybe_exit_fullscreen(self, _event=None):
        try:
            current = bool(self.root.attributes("-fullscreen"))
            self.root.attributes("-fullscreen", not current)
        except tk.TclError:
            pass

    def show_dashboard(self):
        self.nav.show("dashboard")

    def show_inspection(self):
        self.nav.show("inspection")

    def show_recovery(self):
        self.nav.show("recovery")

    def show_erasure(self):
        self.nav.show("erasure")

    def show_system_info(self):
        from modules.dashboard.dashboard import SystemInfoView

        if self.nav._current is not None:
            self.nav._current.destroy()
        view = SystemInfoView(self.nav.container, self)
        view.pack(fill="both", expand=True)
        self.nav._current = view
        self.nav._name = "system"
