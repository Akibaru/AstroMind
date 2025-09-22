import json
import random
import os

def generate_controlled_disposal_scenarios(template_path, output_dir):
    """
    Generates 5 scenarios for a non-standard controlled disposal event and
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
        
        # 1. Generate plausible altitudes for an eccentric graveyard orbit.
        #    The IADC recommended minimum perigee raise is ~235 km + factors.
        #    We will choose a perigee safely above a simplified 250 km minimum.
        perigee_raise = random.randint(250, 400)
        
        # The apogee should be significantly higher to create a noticeable eccentricity.
        apogee_raise = perigee_raise + random.randint(500, 2500)

        # 2. Prepare data dictionary for JSON population
        data = {
            "<perigee_raise>": perigee_raise,
            "<apogee_raise>": apogee_raise,
        }

        # 3. Replace placeholders in a fresh copy of the template
        template_str_iter = template_str_base
        for placeholder, value in data.items():
            template_str_iter = template_str_iter.replace(str(placeholder), str(value))

        # 4. Save the new, populated JSON file inside the specified directory
        output_filename = f'Controlled_Disposal_Scenario_{i}.json'
        output_filepath = os.path.join(output_dir, output_filename)
        
        populated_json = json.loads(template_str_iter)
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(populated_json, f, indent=2, ensure_ascii=False)

        print(f"Successfully generated populated JSON file: {output_filepath}")
        print("  Generated Data:", data)


if __name__ == '__main__':
    # --- Instructions for use ---
    # 1. Save the JSON template above as 'Controlled_Disposal.json' in the same directory.
    # 2. Run this script.
    # 3. A new folder named 'Controlled_Disposal_Scenarios' will be created, containing 5 JSON files.

    template_file = 'Controlled_Disposal.json'
    output_directory = 'Controlled_Disposal_Scenarios'
    
    generate_controlled_disposal_scenarios(
        template_path=template_file,
        output_dir=output_directory
    )