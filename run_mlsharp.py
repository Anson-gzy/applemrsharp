import sys
import os
import shutil
import subprocess
from pathlib import Path
import tempfile

VALID_EXTENSIONS = {'.jpg', '.jpeg', '.png'}
REPO_DIR = os.path.expanduser("~/Documents/applemrsharp")
MODEL_PATH = "sharp_2572gikvuh.pt"
CONDA_PREFIX = os.path.expanduser("~/miniconda3/envs/sharp")

def run_sharp_predict(input_dir, output_dir):
    env = os.environ.copy()
    
    # Prepend conda environment to PATH
    env["PATH"] = f"{CONDA_PREFIX}/bin:" + env.get("PATH", "")
    
    print(f"Running ML Sharp for input: {input_dir}")
    print(f"Outputting to: {output_dir}")
    
    cmd = [
        "sharp", "predict",
        "-i", input_dir,
        "-o", output_dir,
        "-c", MODEL_PATH
    ]
    
    result = subprocess.run(cmd, cwd=REPO_DIR, env=env, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error running prediction:\n{result.stderr}", file=sys.stderr)
    else:
        print(f"Successfully processed images into {output_dir}")

def process_path(target_path):
    target = Path(target_path).resolve()
    
    if target.is_file() and target.suffix.lower() in VALID_EXTENSIONS:
        # Single file case
        output_dir = target.parent / f"{target.stem}_mlsharp"
        output_dir.mkdir(exist_ok=True, parents=True)
        
        with tempfile.TemporaryDirectory() as tmpdirname:
            shutil.copy2(target, tmpdirname)
            run_sharp_predict(tmpdirname, str(output_dir))

    elif target.is_dir():
        # Directory case
        output_dir = target.parent / f"{target.name}_mlsharp"
        output_dir.mkdir(exist_ok=True, parents=True)
        
        with tempfile.TemporaryDirectory() as tmpdirname:
            found_images = False
            for root, _, files in os.walk(target):
                for file in files:
                    file_path = Path(root) / file
                    if file_path.suffix.lower() in VALID_EXTENSIONS:
                        shutil.copy2(file_path, tmpdirname)
                        found_images = True
            
            if found_images:
                run_sharp_predict(tmpdirname, str(output_dir))
            else:
                print(f"No valid images found in {target}")
    else:
        print(f"Ignoring invalid input: {target}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_mlsharp.py <file_or_directory_paths...>")
        sys.exit(1)
        
    for arg in sys.argv[1:]:
        process_path(arg)

if __name__ == "__main__":
    main()
