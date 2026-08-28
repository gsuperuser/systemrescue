import tkinter as tk

from core.errors import AppError
from core.system import collect_system_info
from ui.notifications import Banner
from ui.theme import Theme
from ui.widgets import ActionCard, GhostButton, PrimaryButton, ScrollBody, TechnicalDetails


class DashboardView(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=Theme.BG)
        self.app = app
        body = ScrollBody(self)
        body.pack(fill="both", expand=True)
        content = body.inner
        tk.Label(content, text="Choose your next step", bg=Theme.BG, fg=Theme.TEXT, font=(Theme.FONT, 28, "bold")).pack(anchor="w", pady=(0, 8))
        tk.Label(
            content,
            text="Select an option to continue.",
            bg=Theme.BG,
            fg=Theme.MUTED,
            font=(Theme.FONT, 13),
            wraplength=900,
            justify="left",
        ).pack(anchor="w", pady=(0, 32))

        actions = [
            ("Recover Files", "Look for files that may still\nbe on a drive.", self.app.show_recovery, "recover", False),
            ("Inspect Drive", "See which drives are connected\nand what they contain.", self.app.show_inspection, "inspect", False),
            ("System Information", "See basic information about this\ncomputer and ForensiDrive.", self.app.show_system_info, "info", False),
            ("Erase Data", "Remove information from a drive.\nThis can be permanent.", self.app.show_erasure, "erase", True),
        ]
        grid = tk.Frame(content, bg=Theme.BG)
        grid.pack(fill="both", expand=True, padx=(36, 20))
        grid.columnconfigure(0, weight=1, uniform="actions")
        grid.columnconfigure(1, weight=1, uniform="actions")
        for index, (title, summary, command, icon, danger) in enumerate(actions):
            card = ActionCard(grid, title, summary, "Open", command, icon, danger=danger)
            card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=14, pady=14)


class SystemInfoView(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=Theme.BG)
        self.app = app
        tk.Label(self, text="System information", bg=Theme.BG, fg=Theme.TEXT, font=(Theme.FONT, 22, "bold")).pack(anchor="w")
        tk.Label(self, text="Simple facts about this session.", bg=Theme.BG, fg=Theme.MUTED).pack(anchor="w", pady=(4, 16))
        banner = Banner(self)
        body = ScrollBody(self)
        body.pack(fill="both", expand=True)

        try:
            info = collect_system_info()
        except AppError as exc:
            banner.show(exc.user_message, "error")
            details = TechnicalDetails(body.inner)
            details.pack(fill="x", pady=12)
            details.set_text(exc.combined_technical())
            return

        friendly = [
            ("ForensiDrive version", info["application_version"]),
            ("SystemRescue", info["systemrescue_version"]),
            ("Processor type", info["architecture"]),
            ("Memory available", info["memory"]),
            ("Startup mode", info["boot_mode"]),
        ]
        for label, value in friendly:
            row = tk.Frame(body.inner, bg=Theme.SURFACE)
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label, bg=Theme.SURFACE, fg=Theme.MUTED, font=(Theme.FONT, 12)).pack(anchor="w", padx=16, pady=(10, 0))
            tk.Label(row, text=value, bg=Theme.SURFACE, fg=Theme.TEXT, font=(Theme.FONT, 15, "bold")).pack(anchor="w", padx=16, pady=(0, 10))

        details = TechnicalDetails(body.inner)
        details.pack(fill="x", pady=16)
        technical = "\n".join("%s: %s" % (key, value) for key, value in info.items())
        details.set_text(technical)
        PrimaryButton(self, "Back to Home", command=self.app.show_dashboard).pack(anchor="w", pady=12)
