import customtkinter as ctk
import tkintermapview
from tkinter import messagebox
import math
import config
import map_data
import os
import sys


class SandboxMap(ctk.CTkFrame):
    def __init__(self, parent, controller, simulation_result=None):
        super().__init__(parent)
        self.controller = controller
        self.simulation_result = simulation_result

        self.configure(fg_color=config.BG_COLOR)

        self.current_marker = None
        self.selected_option_key = None
        self.animation_running = False
        self.active_circles = []

        self.setup_layout()
        self.setup_map()
        self.setup_ui_overlay()

    def setup_layout(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

    def setup_map(self):
        # --- FIX: POPRAWNE ŚCIEŻKI DLA EXE ---
        if getattr(sys, 'frozen', False):
            # Jeśli .exe -> folder z plikiem .exe (TRWAŁY)
            app_path = os.path.dirname(sys.executable)
        else:
            # Jeśli .py -> folder ze skryptem
            app_path = os.path.dirname(os.path.abspath(__file__))

        # Baza danych będzie tworzona obok programu
        db_path = os.path.join(app_path, "map_cache.db")
        print(f"[DEBUG] Lokalizacja bazy mapy: {db_path}")

        # use_database_only=False -> WAŻNE: Pozwala pobierać nowe kafelki
        self.map_widget = tkintermapview.TkinterMapView(
            self,
            corner_radius=0,
            database_path=db_path,
            use_database_only=False,
            max_zoom=20
        )
        self.map_widget.grid(row=0, column=0, sticky="nsew")

        self.map_widget.set_tile_server("https://a.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png", max_zoom=20)
        self.map_widget.set_position(config.START_LAT, config.START_LON)
        self.map_widget.set_zoom(config.DEFAULT_ZOOM)
        self.map_widget.add_left_click_map_command(self.on_map_click)

    def destroy(self):
        """Naprawa błędu przy zamykaniu."""
        try:
            if hasattr(self, 'map_widget'):
                self.map_widget.canvas.unbind("<B1-Motion>")
                self.map_widget.canvas.unbind("<ButtonRelease-1>")
                self.map_widget.canvas.unbind("<Button-1>")
        except Exception:
            pass
        super().destroy()

    def setup_ui_overlay(self):
        self.options_panel = ctk.CTkFrame(
            self,
            fg_color=config.BG_COLOR,
            corner_radius=15,
            border_width=2,
            border_color=config.AD_COLOR
        )
        self.options_panel.place(x=20, y=20)

        if self.simulation_result:
            # --- TRYB WYNIKOWY ---
            ctk.CTkLabel(
                self.options_panel,
                text="Gotowy do Detonacji",
                font=("Roboto", 14, "bold"),
                text_color=config.MAIN_TITLE_COLOR
            ).pack(padx=15, pady=(10, 5))

            energy = self.simulation_result.get('energy_kt', 0)

            ctk.CTkLabel(
                self.options_panel,
                text=f"Moc: {energy:.4f} kt",
                font=("Roboto", 16, "bold"),
                text_color=config.FG_COLOR
            ).pack(padx=15, pady=5)

            self.create_legend_item("Kula Ognia", config.BLAST_RED_COLOR)
            self.create_legend_item("Temperatura", config.BLAST_THERMAL_COLOR)
            self.create_legend_item("Radiacja", config.BLAST_GREEN_COLOR)

            ctk.CTkLabel(
                self.options_panel,
                text="Wybierz cel i kliknij START.",
                font=("Roboto", 12),
                text_color=config.AD_WHITE
            ).pack(padx=15, pady=(10, 10))

            self.selected_option_var = None

        else:
            # --- TRYB SANDBOX ---
            ctk.CTkLabel(
                self.options_panel,
                text="Tryb Sandbox",
                font=("Roboto", 14, "bold"),
                text_color="white"
            ).pack(padx=15, pady=(10, 5))

            options_list = list(map_data.BOMB_OPTIONS.keys())
            self.selected_option_var = ctk.StringVar(value=options_list[0])

            self.option_menu = ctk.CTkOptionMenu(
                self.options_panel,
                values=options_list,
                variable=self.selected_option_var,
                width=200,
                fg_color=config.BG_COLOR,
                button_color=config.BTN_COLORS[0],
                button_hover_color=config.BTN_COLORS[1]
            )
            self.option_menu.pack(padx=15, pady=10)

            self.create_legend_item("Kula Ognia", config.BLAST_RED_COLOR)
            self.create_legend_item("Temperatura", config.BLAST_THERMAL_COLOR)
            self.create_legend_item("Radiacja", config.BLAST_GREEN_COLOR)

        ctk.CTkButton(
            self.options_panel,
            text="< Wróć do Menu",
            width=200,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            command=self.controller.show_main_menu
        ).pack(padx=15, pady=(5, 15))

        self.start_btn = ctk.CTkButton(
            self,
            text="START DETONACJI",
            font=("Roboto", 16, "bold"),
            width=250,
            height=50,
            corner_radius=25,
            fg_color=config.BTN_COLORS[0],
            hover_color=config.BTN_COLORS[1],
            border_width=2,
            border_color=config.AD_COLOR,
            command=self.start_simulation
        )
        self.start_btn.place(relx=0.5, rely=0.9, anchor="center")

    def create_legend_item(self, text, color):
        frame = ctk.CTkFrame(self.options_panel, fg_color="transparent", height=20)
        frame.pack(fill="x", padx=20, pady=2)

        color_box = ctk.CTkLabel(frame, text="", fg_color=color, width=15, height=15, corner_radius=3)
        color_box.pack(side="left", padx=(0, 10))

        label = ctk.CTkLabel(frame, text=text, font=("Roboto", 12), text_color="white")
        label.pack(side="left")

    def on_map_click(self, coords):
        if self.animation_running:
            return
        self.map_widget.delete_all_marker()
        self.clear_circles()
        self.current_marker = self.map_widget.set_marker(coords[0], coords[1], text="Cel")

    def clear_circles(self):
        for circle in self.active_circles:
            try:
                circle.delete()
            except:
                pass
        self.active_circles = []

    def start_simulation(self):
        if not self.current_marker:
            messagebox.showwarning("Brak celu", "Najpierw zaznacz cel na mapie!")
            return

        if self.animation_running:
            return

        if self.simulation_result:
            self.targets = [
                {"type": "fire", "r": self.simulation_result.get('radius_fireball', 0), "col": config.BLAST_RED_COLOR},
                {"type": "therm", "r": self.simulation_result.get('radius_thermal', 0),
                 "col": config.BLAST_THERMAL_COLOR},
                {"type": "rad", "r": self.simulation_result.get('radius_radiation', 0),
                 "col": config.BLAST_GREEN_COLOR},
            ]
            max_r = max(t['r'] for t in self.targets)
            self.anim_speed = max(5, int(max_r / 60))
        else:
            choice = self.selected_option_var.get()
            data = map_data.BOMB_OPTIONS[choice]
            self.targets = [
                {"type": "fire", "r": data["radius_fireball"], "col": config.BLAST_RED_COLOR},
                {"type": "therm", "r": data["radius_thermal"], "col": config.BLAST_THERMAL_COLOR},
                {"type": "rad", "r": data["radius_radiation"], "col": config.BLAST_GREEN_COLOR},
            ]
            self.anim_speed = data["speed"]

        self.current_radius = 0
        self.animation_running = True
        self.start_btn.configure(state="disabled", text="SYMULACJA W TOKU...")

        self.animate_step()

    def animate_step(self):
        if not self.animation_running:
            return

        self.current_radius += self.anim_speed
        center = self.current_marker.position

        circles_to_draw = []
        all_finished = True

        for target in self.targets:
            curr_r = min(self.current_radius, target['r'])
            if curr_r < target['r']:
                all_finished = False

            if curr_r > 0:
                circles_to_draw.append({"r": curr_r, "col": target['col']})

        circles_to_draw.sort(key=lambda x: x["r"], reverse=True)

        self.clear_circles()

        if circles_to_draw:
            largest_r = circles_to_draw[0]["r"]
            view_radius = max(largest_r * 2.5, 1000)
            tl, br = self.get_bounding_box(center, view_radius)
            self.map_widget.fit_bounding_box(tl, br)

        for c in circles_to_draw:
            poly = self.get_circle_points(center, c["r"])
            circle_obj = self.map_widget.set_polygon(
                poly,
                fill_color=c["col"],
                outline_color=c["col"],
                border_width=0
            )
            self.active_circles.append(circle_obj)

        if all_finished:
            self.animation_running = False

            if self.simulation_result:
                self.start_btn.configure(
                    state="normal",
                    text="DALEJ (RAPORT)",
                    command=lambda: self.controller.show_final_report(self.simulation_result)
                )
            else:
                self.start_btn.configure(state="normal", text="START DETONACJI")
            return

        self.after(20, self.animate_step)

    def get_bounding_box(self, center, radius_meters):
        lat, lon = center
        lat_conv = 111320
        lon_conv = 40075000 * math.cos(math.radians(lat)) / 360
        d_lat = radius_meters / lat_conv
        d_lon = radius_meters / lon_conv
        return (lat + d_lat, lon - d_lon), (lat - d_lat, lon + d_lon)

    def get_circle_points(self, center, radius_meters, points=40):
        lat, lon = center
        circle_points = []
        lat_conv = 111320
        lon_conv = 40075000 * math.cos(math.radians(lat)) / 360
        for i in range(points):
            angle = math.radians(float(i) / points * 360)
            d_lat = (radius_meters * math.sin(angle)) / lat_conv
            d_lon = (radius_meters * math.cos(angle)) / lon_conv
            circle_points.append((lat + d_lat, lon + d_lon))
        return circle_points