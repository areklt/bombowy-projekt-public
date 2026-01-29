import customtkinter as ctk
import config


class FinalReport(ctk.CTkFrame):
    def __init__(self, parent, controller, simulation_result):
        super().__init__(parent)
        self.controller = controller
        self.result = simulation_result
        self.configure(fg_color=config.BG_COLOR)

        self.create_widgets()

    def create_widgets(self):
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            main_frame,
            text="RAPORT SYMULACJI",
            font=("Roboto Medium", 40),
            text_color=config.MAIN_TITLE_COLOR
        ).pack(pady=(0, 40))

        # Sekcja1
        self.create_info_block(
            main_frame,
            "WARUNKI POCZĄTKOWE",
            [
                f"Materiał: {self.result.get('material', 'N/A')}",
                f"Masa: {self.result.get('mass', 0):.1f} kg",
                f"Wzbogacenie: {self.result.get('enrichment', 0):.1f}%"
            ]
        )

        # Sekcja 2
        yield_kt = self.result.get('energy_kt', 0)
        self.create_info_block(
            main_frame,
            "MOC WYBUCHU",
            [f"{yield_kt:.4f} kiloton TNT"],
            text_color=config.FG_COLOR,
            font_size=24
        )

        # sekcja 3
        r_fire = self.result.get('radius_fireball', 0)
        r_rad = self.result.get('radius_radiation', 0)
        r_therm = self.result.get('radius_thermal', 0)

        self.create_info_block(
            main_frame,
            "STREFY ZNISZCZEŃ (PROMIENIE)",
            [
                f"Kula Ognia (Parowanie): {r_fire:.1f} m",
                f"Śmiertelna Temperatura (Oparzenia): {r_therm:.1f} m",
                f"Radiacja Jonizująca (500 rem): {r_rad:.1f} m"
            ]
        )

        # sekcja 4
        safe_time = self.result.get('safe_time_str', "Brak danych")
        self.create_info_block(
            main_frame,
            "BEZPIECZEŃSTWO TERENU",
            [f"Teren zdatny do zamieszkania za: {safe_time}"]
        )

        ctk.CTkButton(
            main_frame,
            text="POWRÓT DO MENU",
            font=("Roboto", 16, "bold"),
            width=300,
            height=60,
            corner_radius=30,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            command=self.controller.show_main_menu
        ).pack(pady=40)

    def create_info_block(self, parent, title, lines, text_color=config.AD_WHITE, font_size=18):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=10)

        ctk.CTkLabel(
            frame,
            text=title,
            font=("Roboto", 14, "bold"),
            text_color=config.AD_COLOR
        ).pack()

        for line in lines:
            ctk.CTkLabel(
                frame,
                text=line,
                font=("Roboto Mono", font_size),
                text_color=text_color
            ).pack()