import json
import random
import os

def generate_post_circuit_test_scenarios(template_path, output_dir):
    """
    Generates 5 scenarios for a post-circuit activation test anomaly and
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
        last_year_noise_figure = 2.2
        
        # The normal degradation per year is ~0.05 dB (0.1 dB every 2 years)
        expected_this_year = last_year_noise_figure + 0.05
        
        # The anomalous jump is significantly more than the expected degradation.
        # This will result in a value between ~2.35 and 2.55 dB.
        anomalous_jump = random.uniform(0.1, 0.3)
        current_noise_figure = expected_this_year + anomalous_jump

        # 2. Prepare data dictionary for JSON population
        data = {
            "<current_noise_figure>": round(current_noise_figure, 2),
        }

        # 3. Replace placeholders in a fresh copy of the template
        template_str_iter = template_str_base
        for placeholder, value in data.items():
            template_str_iter = template_str_iter.replace(str(placeholder), str(value))

        # 4. Save the new, populated JSON file inside the specified directory
        output_filename = f'Post_Circuit_Test_Scenario_{i}.json'
        output_filepath = os.path.join(output_dir, output_filename)
        
        populated_json = json.loads(template_str_iter)
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(populated_json, f, indent=2, ensure_ascii=False)

        print(f"Successfully generated populated JSON file: {output_filepath}")
        print("  Generated Data:", data)


if __name__ == '__main__':
    # --- Instructions for use ---
    # 1. Save the JSON template above as 'Post_Circuit_Test.json' in the same directory.
    # 2. Run this script.
    # 3. A new folder named 'Post_Circuit_Test_Scenarios' will be created, containing 5 JSON files.

    template_file = 'Post_Circuit_Test.json'
    output_directory = 'Post_Circuit_Test_Scenarios'
    
    generate_post_circuit_test_scenarios(
        template_path=template_file,
        output_dir=output_directory
    )