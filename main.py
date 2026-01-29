import customtkinter as ctk
from tkinter import messagebox
import config
from menu import MainMenu
from sandbox_map import SandboxMap
from simulation_input import SimulationInput
from physics_engine import PhysicsEngine
from final_report import FinalReport

ctk.set_appearance_mode(config.APPEARANCE_MODE)
ctk.set_default_color_theme(config.COLOR_THEME)

class NuclearFissionApp:
    def __init__(self, root):
        self.root = root
        self.root.title(config.APP_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.resizable(True, True)

        self.physics = PhysicsEngine()
        self.show_main_menu()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_main_menu(self):
        self.clear_window()
        menu = MainMenu(self.root, self)
        menu.pack(fill="both", expand=True)

    def show_sandbox_map(self, simulation_result=None):
        self.clear_window()
        map_view = SandboxMap(self.root, self, simulation_result=simulation_result)
        map_view.pack(fill="both", expand=True)

    def show_final_report(self, result_data):
        self.clear_window()
        report = FinalReport(self.root, self, result_data)
        report.pack(fill="both", expand=True)

    def start_simulation(self):
        self.clear_window()
        sim_input = SimulationInput(self.root, self)
        sim_input.pack(fill="both", expand=True)

    def run_physics_simulation(self, mass, enrichment, material, is_reflected):
        print(f"Uruchamiam silnik dla: {material}, {mass}kg, {enrichment}%, Reflektor: {is_reflected}")

        # fizyka tutaj rusza
        result = self.physics.simulate_explosion(mass, enrichment, material, is_reflected)

        print(f"Wynik: {result['message']}, Moc: {result['energy_kt']:.4f} kt")

        if not result['success']:
            messagebox.showwarning("Niepowodzenie", f"{result['message']}\nBrak wybuchu jądrowego.")
            return

        # tutaj fizyka co bedzie
        effects = self.physics.calculate_blast_effects(result['energy_kt'])

        result_data = {
            'mass': mass,
            'enrichment': enrichment,
            'material': material,
            'energy_kt': result['energy_kt'],
            'radius_fireball': effects['r_fireball'],
            'radius_thermal': effects['r_thermal'],
            'radius_radiation': effects['r_radiation'],
            'safe_time_str': effects['safe_time_str'] # Nowe pole tekstowe
        }

        # zmiana na mape
        self.show_sandbox_map(simulation_result=result_data)

    def show_credits(self):
        messagebox.showinfo("Credits", "Twórcy programu:\nKarolina Urbanowicz\nEwa Kociubińska\nArkadiusz Latawiec")

    def start_sandbox_simulation(self):
        messagebox.showinfo("Sandbox", "Tu uruchomi się symulacja Sandbox.")

if __name__ == "__main__":
    root = ctk.CTk()
    root.minsize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
    try:
        root.iconbitmap('atom.ico')
    except:
        pass
    app = NuclearFissionApp(root)
    root.mainloop()