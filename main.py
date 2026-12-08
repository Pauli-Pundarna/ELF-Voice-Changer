import tkinter as tk
from tkinter import ttk
from presets import PRESETS
from voice_engine import VoiceEngine, find_input_devices, find_output_devices

# Färger (samma som i Swift-versionen)
BACKGROUND = "#131820"
SURFACE = "#1e242c"
SURFACE_HIGH = "#272d35"
ACCENT = "#739ed9"
ACCENT_BACKGROUND = "#24344a"
TEXT = "#ebebeb"
TEXT_DIM = "#8f9399"
TEXT_FAINT = "#5c6168"


def clear(frame):
    for child in frame.winfo_children():
        child.destroy()


def make_button(parent, text, command, active=False, size=13):
    # En Label som går att klicka på, eftersom vanliga knappar på Mac inte kan få egen färg
    button = tk.Label(
        parent, text=text, font=("Helvetica", size, "bold"), padx=12, pady=10, cursor="hand2",
        bg=ACCENT_BACKGROUND if active else SURFACE,
        fg=TEXT if active else TEXT_DIM,
    )
    button.bind("<Button-1>", lambda event: command())
    return button


def make_title(parent, text):
    return tk.Label(parent, text=text.upper(), font=("Helvetica", 11, "bold"), bg=BACKGROUND, fg=TEXT_FAINT)


class App:
    def __init__(self, window):
        self.window = window
        self.engine = VoiceEngine()
        self.section = "home"
        self.sidebar_expanded = True
        self.panel_open = False

        window.title("ELF Voice Changer")
        window.geometry("1000x600")
        window.minsize(820, 600)
        window.configure(bg=BACKGROUND)
        window.protocol("WM_DELETE_WINDOW", self.close)

        # Tre kolumner: sidomeny | huvuddel | inställningspanel
        self.sidebar = tk.Frame(window, bg=BACKGROUND, padx=8)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.main = tk.Frame(window, bg=BACKGROUND, padx=28, pady=28)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.panel = tk.Frame(window, bg=SURFACE, width=280, padx=20, pady=20)
        window.columnconfigure(1, weight=1)
        window.rowconfigure(0, weight=1)

        self.draw()

    def draw(self):
        self.draw_sidebar()
        self.draw_main()
        self.draw_panel()

    def close(self):
        self.engine.stop()
        self.window.destroy()

    # --- Sidomeny ---

    def draw_sidebar(self):
        clear(self.sidebar)
        arrow = "◀" if self.sidebar_expanded else "▶"
        toggle = make_button(self.sidebar, arrow, self.toggle_sidebar)
        toggle.configure(bg=BACKGROUND)
        toggle.pack(anchor="e" if self.sidebar_expanded else "center", pady=(14, 20))

        self.sidebar_item("home", "⌂", "Home").pack(fill="x", pady=2)
        self.sidebar_item("custom", "+", "Custom").pack(fill="x", pady=2)
        self.sidebar_item("settings", "⚙", "Settings").pack(side="bottom", fill="x", pady=14)

    def sidebar_item(self, section, icon, label):
        text = f"{icon}   {label}" if self.sidebar_expanded else icon
        item = make_button(self.sidebar, text, lambda: self.show_section(section), active=self.section == section)
        item.configure(anchor="w", width=14 if self.sidebar_expanded else 2)
        if self.section != section:
            item.configure(bg=BACKGROUND)
        return item

    def toggle_sidebar(self):
        self.sidebar_expanded = not self.sidebar_expanded
        self.draw_sidebar()

    def show_section(self, section):
        self.section = section
        self.draw()

    # --- Huvuddel ---

    def draw_main(self):
        clear(self.main)

        header = tk.Frame(self.main, bg=BACKGROUND)
        header.pack(fill="x", pady=(0, 24))
        tk.Label(header, text="E L F", font=("Helvetica", 28, "bold"), bg=BACKGROUND, fg=TEXT).pack(anchor="w")
        titles = {"home": "Voice Changer", "custom": "Custom Voices", "settings": "Settings"}
        make_title(header, titles[self.section]).pack(anchor="w")
        if self.engine.active_preset is not None:
            make_button(header, "☰", self.toggle_panel, active=self.panel_open).place(relx=1, rely=0, anchor="ne")

        if self.section == "home":
            self.draw_home()
        elif self.section == "custom":
            tk.Label(self.main, text="⊕\n\nCustom voices coming soon", font=("Helvetica", 13),
                     bg=BACKGROUND, fg=TEXT_DIM).pack(expand=True)
        else:
            self.draw_settings()

        if self.engine.error_message:
            tk.Label(self.main, text=self.engine.error_message, bg=BACKGROUND, fg="#e06666",
                     wraplength=500, justify="left").pack(anchor="w", pady=20)

    def draw_home(self):
        modes = tk.Frame(self.main, bg=BACKGROUND)
        modes.pack(fill="x", pady=(0, 20))
        for column, (text, mode) in enumerate([("◎  Listen", "monitor"), ("≈  Effect", "effect"), ("■  Stop", "off")]):
            button = make_button(modes, text, lambda m=mode: self.set_mode(m), active=self.engine.mode == mode)
            button.grid(row=0, column=column, sticky="ew", padx=5)
            modes.columnconfigure(column, weight=1)

        make_title(self.main, "Presets").pack(anchor="w", pady=(0, 10))
        grid = tk.Frame(self.main, bg=BACKGROUND)
        grid.pack(fill="x")
        for number, preset in enumerate(PRESETS):
            active = self.engine.active_preset is preset
            card = make_button(grid, f"{preset['icon']}\n{preset['name']}",
                               lambda p=preset: self.choose_preset(p), active=active)
            card.configure(pady=16)
            card.grid(row=number // 3, column=number % 3, sticky="ew", padx=5, pady=5)
            grid.columnconfigure(number % 3, weight=1)

    def draw_settings(self):
        make_title(self.main, "Audio Devices").pack(anchor="w", pady=(0, 20))
        self.device_menu("🎤  Input", find_input_devices(), self.engine.input_device, self.engine.set_input_device)
        self.device_menu("🔊  Output", find_output_devices(), self.engine.output_device, self.engine.set_output_device)
        make_button(self.main, "↻  Refresh devices", self.draw_main, size=12).pack(anchor="w", pady=10)

    def device_menu(self, label, devices, selected, on_select):
        tk.Label(self.main, text=label, font=("Helvetica", 13, "bold"), bg=BACKGROUND, fg=TEXT).pack(anchor="w")
        names = [name for index, name in devices]
        menu = ttk.Combobox(self.main, values=names, state="readonly", width=40)
        for index, name in devices:
            if index == selected:
                menu.set(name)
        if not devices:
            menu.set("No devices available")
        menu.bind("<<ComboboxSelected>>", lambda event: self.choose_device(on_select, devices[menu.current()][0]))
        menu.pack(anchor="w", pady=(8, 20))

    def choose_device(self, on_select, index):
        on_select(index)
        self.draw_main()

    def set_mode(self, mode):
        if mode == "off":
            self.engine.stop()
        else:
            self.engine.start(mode)
        self.draw_main()

    def choose_preset(self, preset):
        if self.engine.active_preset is None:
            self.panel_open = True
        self.engine.apply_preset(preset)
        if self.engine.mode != "effect":
            self.engine.start("effect")
        self.draw()

    # --- Inställningspanel till höger ---

    def toggle_panel(self):
        self.panel_open = not self.panel_open
        self.draw()

    def draw_panel(self):
        clear(self.panel)
        preset = self.engine.active_preset
        if not self.panel_open or preset is None:
            self.panel.grid_remove()
            return
        self.panel.grid(row=0, column=2, sticky="ns")
        self.panel.grid_propagate(False)

        tk.Label(self.panel, text=preset["icon"], font=("Helvetica", 40), width=3, pady=10,
                 bg=SURFACE_HIGH, fg=ACCENT).pack(pady=(24, 10))
        tk.Label(self.panel, text=preset["name"], font=("Helvetica", 15, "bold"), bg=SURFACE, fg=TEXT).pack()
        tk.Label(self.panel, text="SELECTED VOICE", font=("Helvetica", 10), bg=SURFACE, fg=TEXT_FAINT).pack()
        tk.Label(self.panel, text="FINE TUNE", font=("Helvetica", 11, "bold"),
                 bg=SURFACE, fg=TEXT_FAINT).pack(anchor="w", pady=(30, 10))

        self.slider("Pitch (cents)", "pitch", -2400, 2400, 1)
        self.slider("Rate", "rate", 0.5, 2.0, 0.01)
        self.slider("Reverb (%)", "reverb", 0, 100, 1)
        self.slider("Output", "output_volume", 0, 1, 0.01)

    def slider(self, label, setting, lowest, highest, step):
        tk.Label(self.panel, text=label, font=("Helvetica", 12), bg=SURFACE, fg=TEXT_DIM).pack(anchor="w")
        scale = tk.Scale(
            self.panel, from_=lowest, to=highest, resolution=step, orient="horizontal",
            bg=SURFACE, fg=TEXT_DIM, troughcolor=SURFACE_HIGH, highlightthickness=0, borderwidth=0,
            command=lambda value: setattr(self.engine, setting, float(value)),
        )
        scale.set(getattr(self.engine, setting))
        scale.pack(fill="x", pady=(0, 12))


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
