import json
import random
import os

def generate_on_orbit_testing_scenarios(template_path, output_dir):
    """
    Generates 5 scenarios for an ambiguous on-orbit testing event and
    saves them in a dedicated directory.

    Args:
        template_path (str): Path to the JSON template file with placeholders.
        output_dir (str): Name of the directory to save the output files in.
    """
    # Create the output directory if it doesn't exist
    try:
        os.makedirs(output_dir, exist_ok=True)
        print(f"Output directory '{output_dir}' is ready.")
    except OSError as e:
        print(f"Error creating directory {output_dir}: {e}")
        return

    # Load the JSON template string once
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            template_str_base = f.read()
    except FileNotFoundError:
        print(f"Error: Template file not found at '{template_path}'")
        return

    # Loop to generate 5 distinct scenario files
    for i in range(1, 6):
        print(f"\n--- Generating Scenario {i} ---")
        
        # 1. Generate plausible parameters for the scenario.
        # A nominal expected signal power in dBW (decibels relative to 1 Watt).
        expected_power = round(random.uniform(-125.0, -115.0), 2)
        
        # A significant power deficit due to atmospheric loss (e.g., 3 to 10 dB).
        power_deficit = round(random.uniform(3.0, 10.0), 2)
        
        # The actual received power.
        received_power = expected_power - power_deficit

        # 2. Prepare data dictionary for JSON population
        data = {
            "<expected_power>": expected_power,
            "<received_power>": round(received_power, 2),
            "<power_deficit>": power_deficit,
        }

        # 3. Replace placeholders in a fresh copy of the template
        template_str_iter = template_str_base
        for placeholder, value in data.items():
            template_str_iter = template_str_iter.replace(str(placeholder), str(value))

        # 4. Save the new, populated JSON file inside the specified directory
        output_filename = f'On_Orbit_Testing_Scenario_{i}.json'
        output_filepath = os.path.join(output_dir, output_filename)
        
        populated_json = json.loads(template_str_iter)
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(populated_json, f, indent=2, ensure_ascii=False)

        print(f"Successfully generated populated JSON file: {output_filepath}")
        print("  Generated Data:", data)


if __name__ == '__main__':
    # --- Instructions for use ---
    # 1. Save the JSON template above as 'On_Orbit_Testing.json' in the same directory.
    # 2. Run this script.
    # 3. A new folder named 'On_Orbit_Testing_Scenarios' will be created, containing 5 JSON files.

    template_file = 'On_Orbit_Testing.json'
    output_directory = 'On_Orbit_Testing_Scenarios'
    
    generate_on_orbit_testing_scenarios(
        template_path=template_file,
        output_dir=output_directory
    )