import json
import random
import os

def generate_collision_scenarios(template_path, output_dir):
    """
    Generates 5 scenarios for a failed collision avoidance maneuver and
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
        
        # 1. Generate plausible Probability of Collision (PoC) values.
        #    High risk is often considered > 1.0E-04. Critical risk is > 1.0E-02.
        
        # Initial PoC is in the 'high risk' maneuver threshold.
        initial_poc = random.uniform(1e-4, 9e-3)
        
        # Final PoC is in the 'critical risk' zone.
        final_poc = random.uniform(1e-2, 5e-1)

        # 2. Prepare data dictionary for JSON population, formatting to scientific notation.
        data = {
            "<initial_poc>": f"{initial_poc:.2E}",
            "<final_poc>": f"{final_poc:.2E}",
        }

        # 3. Replace placeholders in a fresh copy of the template
        template_str_iter = template_str_base
        for placeholder, value in data.items():
            template_str_iter = template_str_iter.replace(str(placeholder), str(value))

        # 4. Save the new, populated JSON file inside the specified directory
        output_filename = f'Collision_Scenario_{i}.json'
        output_filepath = os.path.join(output_dir, output_filename)
        
        populated_json = json.loads(template_str_iter)
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(populated_json, f, indent=2, ensure_ascii=False)

        print(f"Successfully generated populated JSON file: {output_filepath}")
        print("  Generated Data:", data)


if __name__ == '__main__':
    # --- Instructions for use ---
    # 1. Save the JSON template above as 'Collision.json' in the same directory.
    # 2. Run this script.
    # 3. A new folder named 'Collision_Scenarios' will be created, containing 5 JSON files.

    template_file = 'Collision.json'
    output_directory = 'Collision_Scenarios'
    
    generate_collision_scenarios(
        template_path=template_file,
        output_dir=output_directory
    )