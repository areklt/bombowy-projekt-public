import numpy as np
from scipy.integrate import solve_ivp
import config


class PhysicsEngine:
    def __init__(self):
        # Stałe fizyczne
        self.NEUTRON_LIFETIME = 1e-8
        self.ENERGY_PER_FISSION = 3.2e-11
        self.AVOGADRO = 6.022e23
        self.MOLAR_MASS_U235 = 0.235

        self.CRITICAL_MASS_U235 = config.CRITICAL_MASS_U235
        self.CRITICAL_MASS_PU239 = config.CRITICAL_MASS_PU239

    def calculate_critical_mass(self, enrichment_percent, material_type, is_reflected):
        if enrichment_percent < 20:
            return float('inf')

        if material_type == "Pluton-239":
            base_mass = self.CRITICAL_MASS_PU239
        else:
            base_mass = self.CRITICAL_MASS_U235

        # Skalowanie masaa w zaleznosci od wzbogacenia
        critical_mass = base_mass * (93.0 / max(enrichment_percent, 1.0)) ** 1.8

        if is_reflected:
            critical_mass /= 2.0

        return critical_mass

    def reactor_kinetics(self, t, y, reactivity_initial, alpha_feedback):
        N, E = y
        rho = reactivity_initial - (alpha_feedback * E)
        dNdt = (rho / self.NEUTRON_LIFETIME) * N
        dEdt = N * self.ENERGY_PER_FISSION / self.NEUTRON_LIFETIME
        return [dNdt, dEdt]

    def simulate_explosion(self, mass_kg, enrichment_percent, material_type, is_reflected):
        crit_mass = self.calculate_critical_mass(enrichment_percent, material_type, is_reflected)

        result = {
            "success": False,
            "energy_joules": 0,
            "energy_kt": 0,
            "message": "",
            "debug_critical_mass": crit_mass
        }

        if mass_kg < crit_mass:
            ref_msg = " (z reflektorem)" if is_reflected else ""
            result["message"] = f"Masa podkrytyczna dla {material_type}{ref_msg}.\n(Wymagane: {crit_mass:.1f} kg)"
            return result

        reactivity = (mass_kg - crit_mass) / crit_mass * 0.1
        alpha_feedback = 1e-13
        y0 = [1000.0, 0.0]
        t_span = (0, 1e-6)
        t_eval = np.linspace(0, 1e-6, 1000)

        try:
            solution = solve_ivp(
                self.reactor_kinetics,
                t_span,
                y0,
                t_eval=t_eval,
                args=(reactivity, alpha_feedback),
                method='RK45'
            )

            final_energy_joules = solution.y[1][-1]
            yield_kt = final_energy_joules / 4.184e12

            if yield_kt < 0.001:
                result["message"] = "Niewypał. Reakcja zgasła zbyt szybko."
            else:
                result["success"] = True
                result["message"] = f"Udany wybuch ({material_type})."

            result["energy_joules"] = final_energy_joules
            result["energy_kt"] = yield_kt
            result["time_data"] = solution.t
            result["power_data"] = solution.y[0]

        except Exception as e:
            result["message"] = f"Błąd obliczeń: {str(e)}"
            print(f"Błąd symulacji: {e}")

        return result

    def calculate_blast_effects(self, yield_kt):
        #Modele przybliżone na podstawie 'The Effects of Nuclear Weapons'.
        Y = max(yield_kt, 0.001)

        # 1 Kula Ognia
        r_fireball = 70 * (Y ** 0.4)

        # 2 Promieniowanie Cieplne
        r_thermal = 600 * (Y ** 0.5)

        # 3 Radiacja Jonizująca
        r_radiation = 800 * (Y ** 0.2)

        # 4 czas powrotu
        # Przybliżenie- Początkowa moc dawki w epicentrum ~ 1000 R/h na kt
        # Bezpieczny poziom ~ 0.0002 R/h
        # Prawo Way-Wignera: I = I_0 * t^-1.2

        initial_dose_rate = 1000 * Y
        safe_dose_rate = 0.0002

        if initial_dose_rate > safe_dose_rate:
            hours_safe = (safe_dose_rate / initial_dose_rate) ** (1 / -1.2)
        else:
            hours_safe = 0

        if hours_safe < 24:
            safe_time_str = f"{hours_safe:.1f} godzin"
        elif hours_safe < 24 * 30:
            safe_time_str = f"{hours_safe / 24:.1f} dni"
        elif hours_safe < 24 * 365:
            safe_time_str = f"{hours_safe / (24 * 30):.1f} miesięcy"
        else:
            safe_time_str = f"{hours_safe / (24 * 365):.1f} lat"

        return {
            "r_fireball": r_fireball,
            "r_thermal": r_thermal,
            "r_radiation": r_radiation,
            "safe_time_str": safe_time_str
        }