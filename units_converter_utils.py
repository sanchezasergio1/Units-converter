# Functions to get molar mass

import re
import json
from pathlib import Path
from collections import defaultdict

# Load atomic masses from JSON
DATA_PATH = Path(__file__).parent / 'atomic_masses.json'
with open(DATA_PATH, 'r', encoding='utf-8') as f:
    atomic_masses = json.load(f)


def calculate_molar_mass(formula):
    """
    Calculate the molar mass of a chemical formula.

    Parameters:
        formula (str): The chemical formula (e.g., 'H2O', 'CuSO4·5H2O').

    Returns:
        float: The total molar mass in g/mol.
    """
    element_counts = parse_formula_extended(formula)
    total_mass = 0
    for element, count in element_counts.items():
        try:
            atomic_mass = atomic_masses[element]
        except KeyError:
            raise ValueError(f"Unknown element: {element}")
        total_mass += atomic_mass * count
    return total_mass


def parse_formula_extended(formula):
    # Replace alternative bracket symbols with standard parentheses
    formula = formula.replace('[', '(').replace(']', ')')
    formula = formula.replace('{', '(').replace('}', ')')
    formula = formula.replace('·', '.')
    formula = formula.replace(' ', '')

    # Handle dot-separated parts (e.g., CuSO4·5H2O)
    parts = formula.split('.')
    total_counts = defaultdict(int)

    for part in parts:
        # Handle leading numeric multiplier (e.g., 5H2O)
        match = re.match(r'^(\d+)([A-Z\(])', part)
        if match:
            coeff = int(match.group(1))
            subformula = part[len(match.group(1)):]
        else:
            coeff = 1
            subformula = part

        counts = _parse(subformula)
        for el, cnt in counts.items():
            total_counts[el] += cnt * coeff

    return dict(total_counts)


def _parse(formula):
    # Tokenize the formula: elements, numbers, parentheses
    tokens = re.findall(r'[A-Z][a-z]?|\d+|\(|\)', formula)

    def merge_counts(list_of_dicts):
        total = defaultdict(int)
        for d in list_of_dicts:
            for el, cnt in d.items():
                total[el] += cnt
        return total

    def multiply_counts(counts, multiplier):
        return {el: cnt * multiplier for el, cnt in counts.items()}

    def parse(tokens):
        stack = []
        i = 0
        while i < len(tokens):
            token = tokens[i]
            if token == '(':
                # Recursively parse inside parentheses
                sub_counts, jump = parse(tokens[i + 1:])
                i += jump + 1
                multiplier = 1
                if i < len(tokens) and tokens[i].isdigit():
                    multiplier = int(tokens[i])
                    i += 1
                stack.append(multiply_counts(sub_counts, multiplier))
            elif token == ')':
                return merge_counts(stack), i + 1
            elif re.match(r'[A-Z][a-z]?', token):
                element = token
                count = 1
                if i + 1 < len(tokens) and tokens[i + 1].isdigit():
                    count = int(tokens[i + 1])
                    i += 1
                stack.append({element: count})
                i += 1
            else:
                i += 1
        return merge_counts(stack), i

    parsed_counts, _ = parse(tokens)
    return parsed_counts


"""
Utility functions for common chemical unit conversions.

Covers conversions between:
- Mass and moles
- Moles and number of particles
- Mass and volume (using density)
- Molarity and moles
- ppm and mg/L
- % w/v and molarity
"""

AVOGADRO_NUMBER = 6.02214076e23  # particles/mol

# 🧪 Mass ↔ Moles


def mass_to_moles(mass, formula):
    """Convert mass (g) to moles using chemical formula."""
    molar_mass = calculate_molar_mass(formula)
    return mass / molar_mass


def moles_to_mass(moles, formula):
    """Convert moles to mass (g) using chemical formula."""
    molar_mass = calculate_molar_mass(formula)
    return moles * molar_mass

# 🧬 Moles ↔ Particles


def moles_to_particles(moles):
    """Convert moles to number of particles (atoms, ions, molecules)."""
    return moles * AVOGADRO_NUMBER


def particles_to_moles(particles):
    """Convert number of particles to moles."""
    return particles / AVOGADRO_NUMBER

# ⚖️ Mass ↔ Volume (using density)


def mass_to_volume(mass, density):
    """Convert mass (g) to volume (mL) using density (g/mL)."""
    return mass / density


def volume_to_mass(volume, density):
    """Convert volume (mL) to mass (g) using density (g/mL)."""
    return volume * density

# 🧫 Molarity ↔ Moles


def molarity_to_moles(molarity, volume_L):
    """Convert molarity (mol/L) and volume (L) to moles."""
    return molarity * volume_L


def moles_to_molarity(moles, volume_L):
    """Convert moles and volume (L) to molarity (mol/L)."""
    return moles / volume_L

# 💧 ppm ↔ mg/L (aqueous solutions)


def ppm_to_mg_per_L(ppm):
    """Convert ppm to mg/L for dilute aqueous solutions."""
    return ppm  # 1 ppm = 1 mg/L in water


def mg_per_L_to_ppm(mg_per_L):
    """Convert mg/L to ppm for dilute aqueous solutions."""
    return mg_per_L

# 🧴 % w/v ↔ Molarity


def percent_wv_to_molarity(percent_wv, formula):
    """
    Convert % w/v (g per 100 mL) to molarity (mol/L).
    Example: 5% w/v NaCl = 50 g/L → 50 / molar_mass = mol/L
    """
    molar_mass = calculate_molar_mass(formula)
    grams_per_L = percent_wv * 10
    return grams_per_L / molar_mass


def molarity_to_percent_wv(molarity, formula):
    """
    Convert molarity (mol/L) to % w/v.
    Example: 1 mol/L NaCl → 58.5 g/L → 5.85 % w/v
    """
    molar_mass = calculate_molar_mass(formula)
    grams_per_L = molarity * molar_mass
    return grams_per_L / 10


# chemical_unit_converter.py

def run_unit_converter():
    print("=== 🧪 Chemical Unit Converter ===")
    print("Type 'exit' at any time to quit.\n")

    while True:
        print("Select a conversion type:")
        print("1. Mass → Moles")
        print("2. Moles → Mass")
        print("3. Moles → Particles")
        print("4. Particles → Moles")
        print("5. Mass ↔ Volume (needs density)")
        print("6. Molarity ↔ Moles")
        print("7. ppm ↔ mg/L")
        print("8. % w/v ↔ Molarity")
        choice = input("Enter choice (1-8): ").strip()

        if choice.lower() == "exit":
            print("Exiting converter. Goodbye!")
            break

        try:
            if choice == "1":
                mass = float(input("Enter mass (g): "))
                formula = input("Enter chemical formula (e.g., H2O): ")
                result = mass_to_moles(mass, formula)
                print(f"Moles = {result:.4f}")

            elif choice == "2":
                moles = float(input("Enter moles: "))
                formula = input("Enter chemical formula (e.g., H2O): ")
                result = moles_to_mass(moles, formula)
                print(f"Mass = {result:.4f} g")

            elif choice == "3":
                moles = float(input("Enter moles: "))
                result = moles_to_particles(moles)
                print(f"Particles = {result:.2e}")

            elif choice == "4":
                particles = float(input("Enter number of particles: "))
                result = particles_to_moles(particles)
                print(f"Moles = {result:.4f}")

            elif choice == "5":
                direction = input(
                    "Convert (m)ass to volume or (v)olume to mass? ").strip().lower()
                density = float(input("Enter density (g/mL): "))
                if direction == "m":
                    mass = float(input("Enter mass (g): "))
                    result = mass_to_volume(mass, density)
                    print(f"Volume = {result:.2f} mL")
                else:
                    volume = float(input("Enter volume (mL): "))
                    result = volume_to_mass(volume, density)
                    print(f"Mass = {result:.2f} g")

            elif choice == "6":
                direction = input(
                    "Convert (m)olarity to moles or (n)moles to molarity? ").strip().lower()
                volume = float(input("Enter volume (L): "))
                if direction == "m":
                    molarity = float(input("Enter molarity (mol/L): "))
                    result = molarity_to_moles(molarity, volume)
                    print(f"Moles = {result:.4f}")
                else:
                    moles = float(input("Enter moles: "))
                    result = moles_to_molarity(moles, volume)
                    print(f"Molarity = {result:.4f} mol/L")

            elif choice == "7":
                direction = input(
                    "Convert (p)pm to mg/L or (m)g/L to ppm? ").strip().lower()
                value = float(input("Enter value: "))
                if direction == "p":
                    print(f"{value} ppm = {ppm_to_mg_per_L(value):.2f} mg/L")
                else:
                    print(f"{value} mg/L = {mg_per_L_to_ppm(value):.2f} ppm")

            elif choice == "8":
                direction = input(
                    "Convert (% w/v to molarity) or (molarity to % w/v)? (w/m): ").strip().lower()
                formula = input(
                    "Enter chemical formula (e.g., NaCl): ").strip()
                if direction == "w":
                    percent = float(input("Enter % w/v: "))
                    result = percent_wv_to_molarity(percent, formula)
                    print(f"Molarity = {result:.4f} mol/L")
                else:
                    molarity = float(input("Enter molarity (mol/L): "))
                    result = molarity_to_percent_wv(molarity, formula)
                    print(f"% w/v = {result:.2f}")

            else:
                print("Invalid option. Please choose a number from 1 to 8.")
        except Exception as e:
            print(f"❌ Error: {e}")
        print("---\n")
