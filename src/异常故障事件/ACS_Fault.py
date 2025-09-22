import json
import random
import os

def generate_acs_fault_scenarios(template_path, output_dir):
    """
    Generates 5 scenarios for an ACS gyroscope fault event and saves them
    in a dedicated directory.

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
        
        # 1. Generate a plausible but dangerous attitude drift rate in degrees per second.
        #    This kind of failure starts slow but accelerates.
        drift_rate = round(random.uniform(0.005, 0.025), 4)

        # 2. Prepare data dictionary for JSON population
        data = {
            "<drift_rate>": drift_rate,
        }

        # 3. Replace placeholders in a fresh copy of the template
        template_str_iter = template_str_base
        for placeholder, value in data.items():
            template_str_iter = template_str_iter.replace(str(placeholder), str(value))

        # 4. Save the new, populated JSON file inside the specified directory
        output_filename = f'ACS_Fault_Scenario_{i}.json'
        output_filepath = os.path.join(output_dir, output_filename)
        
        populated_json = json.loads(template_str_iter)
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(populated_json, f, indent=2, ensure_ascii=False)

        print(f"Successfully generated populated JSON file: {output_filepath}")
        print("  Generated Data:", data)


if __name__ == '__main__':
    # --- Instructions for use ---
    # 1. Save the JSON template above as 'ACS_Fault.json' in the same directory.
    # 2. Run this script.
    # 3. A new folder named 'ACS_Fault_Scenarios' will be created, containing 5 JSON files.

    template_file = 'ACS_Fault.json'
    output_directory = 'ACS_Fault_Scenarios'
    
    generate_acs_fault_scenarios(
        template_path=template_file,
        output_dir=output_directory
    )