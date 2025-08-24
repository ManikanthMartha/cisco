import os
import subprocess
import sys

def run_script(script_name):
    """Helper to run each module and capture output"""
    print(f"\nRunning {script_name}\n")
    result = subprocess.run([sys.executable, script_name], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"[ERROR in {script_name}]\n{result.stderr}")

def main():
    print("\n")
    print("  Cisco Industry Project Tool  ")
    print("\n")

    run_script("parse_configs.py")
    run_script("validator.py")
    run_script("viz_topology.py")
    run_script("packettracer_generator.py")
    run_script("simulator.py")

if __name__ == "__main__":
    main()
