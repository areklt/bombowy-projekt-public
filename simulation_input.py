from tkinter import messagebox

import customtkinter as ctk
import config


class SimulationInput(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color=config.BG_COLOR)
        self.setup_ui()

    def setup_ui(self):
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            center_frame,
            text="Konfiguracja Głowicy",
            font=("Roboto Medium", 28),
            text_color=config.MAIN_TITLE_COLOR
        ).pack(pady=(0, 20))

        self.material_var = ctk.StringVar(value="")

        self.create_choice_group(
            parent=center_frame,
            title="Wybierz Materiał",
            variable=self.material_var,
            options=[("Uran-235", "Uran-235"), ("Pluton-239", "Pluton-239")],
            unit=""
        )

        self.mass_var = ctk.DoubleVar(value=50.0)
        self.create_slider_group(
            parent=center_frame,
            title="Masa Materiału (kg)",
            variable=self.mass_var,
            min_val=1,
            max_val=1000,
            unit="kg"
        )

        self.enrichment_var = ctk.DoubleVar(value=90.0)
        self.create_slider_group(
            parent=center_frame,
            title="Stopień Wzbogacenia (%)",
            variable=self.enrichment_var,
            min_val=0,
            max_val=100,
            unit="%"
        )

        self.reflector_var = ctk.BooleanVar(value=False)
        self.create_switch(
            parent=center_frame,
            text="Zastosuj Reflektor Neutronów (Beryl)",
            variable=self.reflector_var
        )

        btn_next = ctk.CTkButton(
            center_frame,
            text="ROZPOCZNIJ REAKCJĘ",
            font=("Roboto", 16, "bold"),
            width=250,
            height=50,
            corner_radius=25,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            command=self.start_physics_calculation
        )
        btn_next.pack(pady=30)

        btn_back = ctk.CTkButton(
            center_frame,
            text="Anuluj",
            font=("Roboto", 14),
            width=150,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            command=self.controller.show_main_menu
        )
        btn_back.pack(pady=10)

    def create_switch(self, parent, text, variable):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=10)

        switch = ctk.CTkSwitch(
            frame,
            text=text,
            variable=variable,
            font=("Roboto", 14),
            text_color=config.AD_WHITE,
            progress_color=config.BTN_COLORS[0],
            button_color=config.AD_WHITE,
            button_hover_color=config.BTN_COLORS[1]
        )
        switch.pack()

    def create_slider_group(self, parent, title, variable, min_val, max_val, unit):
        frame = ctk.CTkFrame(parent, fg_color=config.AD_COLOR, corner_radius=10)
        frame.pack(pady=10, fill="x", padx=10)

        ctk.CTkLabel(
            frame,
            text=title,
            font=("Roboto", 14, "bold"),
            text_color=config.AD_WHITE
        ).pack(pady=(10, 5))

        value_label = ctk.CTkLabel(
            frame,
            text=f"{variable.get():.1f} {unit}",
            font=("Roboto Mono", 18),
            text_color=config.AD_WHITE
        )
        value_label.pack(pady=5)

        def update_label(value):
            value_label.configure(text=f"{float(value):.1f} {unit}")

        slider = ctk.CTkSlider(
            frame,
            from_=min_val,
            to=max_val,
            number_of_steps=1000,
            variable=variable,
            command=update_label,
            width=300,
            progress_color=config.BTN_COLORS,
            button_color=config.BTN_COLORS[0],
            button_hover_color=config.BTN_COLORS[1]
        )
        slider.pack(pady=(5, 15))

    def create_choice_group(self, parent, title, variable, options, unit=""):
        frame = ctk.CTkFrame(parent, fg_color=config.AD_COLOR, corner_radius=10)
        frame.pack(pady=10, fill="x", padx=10)

        ctk.CTkLabel(
            frame,
            text=title,
            font=("Roboto", 14, "bold"),
            text_color=config.AD_WHITE
        ).pack(pady=(10, 5))

        value_label = ctk.CTkLabel(
            frame,
            text=f"{variable.get()} {unit}",
            font=("Roboto Mono", 18),
            text_color=config.AD_WHITE
        )
        value_label.pack(pady=5)

        def select_option(value):
            variable.set(value)
            value_label.configure(text=f"{value} {unit}")

        buttons_frame = ctk.CTkFrame(frame, fg_color="transparent")
        buttons_frame.pack(pady=(5, 15))

        for text, value in options:
            btn = ctk.CTkButton(
                buttons_frame,
                text=text,
                width=150,
                height=45,
                font=("Roboto", 12, "bold"),
                fg_color=config.BTN_COLORS[1],
                hover_color=config.BTN_COLORS[0],
                command=lambda v=value: select_option(v)
            )
            btn.pack(side="left", padx=10)

    def start_physics_calculation(self):
        mass = self.mass_var.get()
        enrichment = self.enrichment_var.get()
        material = self.material_var.get()
        is_reflected = self.reflector_var.get()

        if not material:
            messagebox.showwarning("Błąd", "Wybierz materiał (Uran/Pluton)!")
            return

        if hasattr(self.controller, 'run_physics_simulation'):
            self.controller.run_physics_simulation(mass, enrichment, material, is_reflected)
        else:
            print("Metoda run_physics_simulation nie zaimplementowana.")