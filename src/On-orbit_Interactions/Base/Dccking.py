import json
import random

def generate_docking_abort_data_and_json(template_path, output_path):
    """
    Generates data for a docking abort scenario and populates a JSON template.

    Args:
        template_path (str): Path to the JSON template file with placeholders.
        output_path (str): Path to save the populated JSON file.
    """
    # Generate a plausible delta-v value (m/s) for a docking abort maneuver.
    # This value doesn't need to be large, just enough to ensure safe separation.
    abort_dv = round(random.uniform(0.5, 3.0), 2)

    data = {
        "<dv_tangential_mps>": abort_dv
    }

    # Load the JSON template file
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            template_str = f.read()
    except FileNotFoundError:
        print(f"Error: Template file not found at '{template_path}'")
        return

    # Replace placeholders
    for placeholder, value in data.items():
        template_str = template_str.replace(placeholder, str(value))

    # Save the new, populated JSON file
    populated_json = json.loads(template_str)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(populated_json, f, indent=2, ensure_ascii=False)

    print(f"Successfully generated populated JSON file: {output_path}")
    print(f"Generated Data: delta_v = {abort_dv} m/s")


if __name__ == '__main__':
    # --- Instructions for use ---
    # 1. Save the JSON template above as 'docking_template_en.json'.
    # 2. Run this script.

    template_file = 'docking.json'

    # Loop to generate 3 slightly different Q&A sets
    for i in range(1, 4):
        output_file = f'populated_docking_scenario_{i}.json'
        print(f"\n--- Generating Scenario {i} ---")
        generate_docking_abort_data_and_json(
            template_path=template_file,
            output_path=output_file
        )