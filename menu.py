import customtkinter as ctk
import config


class MainMenu(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color=config.BG_COLOR)
        self.create_widgets()

    def create_widgets(self):
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Tytuł
        title_label = ctk.CTkLabel(
            center_frame,
            text="Symulator Rozszczepienia",
            font=("Roboto Medium", 32),
            text_color=config.MAIN_TITLE_COLOR
        )
        title_label.pack(pady=(0, 40))

        # Przycisk 1
        btn_sim = ctk.CTkButton(
            center_frame,
            text="1. SYMULACJA",
            font=("Roboto", 16),
            width=250,
            height=50,
            corner_radius=10,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            border_width=2,
            border_color=config.AD_COLOR,
            command=self.controller.start_simulation
        )
        btn_sim.pack(pady=10)

        # Przycisk 2
        btn_sandbox = ctk.CTkButton(
            center_frame,
            text="2. MAPA (SANDBOX)",
            font=("Roboto", 16),
            width=250,
            height=50,
            corner_radius=10,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            border_width=2,
            border_color=config.AD_COLOR,
            command=self.controller.show_sandbox_map
        )
        btn_sandbox.pack(pady=10)

        # Przycisk 3
        btn_credits = ctk.CTkButton(
            center_frame,
            text="3. CREDITS",
            font=("Roboto", 16),
            width=250,
            height=50,
            corner_radius=10,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            border_width=2,
            border_color=config.AD_COLOR,
            command=self.controller.show_credits
        )
        btn_credits.pack(pady=10)

        # Przycisk Wyjście
        btn_exit = ctk.CTkButton(
            center_frame,
            text="EXIT",
            font=("Roboto", 14),
            width=150,
            height=40,
            corner_radius=5,
            fg_color=config.BTN_EXIT_COLORS[0],
            hover_color=config.BTN_EXIT_COLORS[1],
            command=self.controller.root.quit
        )
        btn_exit.pack(pady=(30, 0))