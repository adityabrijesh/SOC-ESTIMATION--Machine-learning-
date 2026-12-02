import sys
import subprocess

print("--- SOC PIPELINE: AUTOMATED ENVIRONMENT SETUP ---\n")
print(f"Using Python Engine: {sys.executable}\n")

# The exact 5 libraries needed for the 0-100% pipeline
required_libraries = {
    'pyserial': 'serial',
    'pandas': 'pandas',
    'numpy': 'numpy',
    'scikit-learn': 'sklearn',
    'matplotlib': 'matplotlib'
}

missing_packages = []

# Check what is currently installed
for pip_name, module_name in required_libraries.items():
    try:
        __import__(module_name)
        print(f"[OK] {pip_name} is already installed.")
    except ImportError:
        print(f"[MISSING] {pip_name} not found. Tagged for installation.")
        missing_packages.append(pip_name)

print("-" * 50)

# Automatically install anything that is missing
if missing_packages:
    print(f"\nInitiating automatic installation for: {', '.join(missing_packages)}")
    print("Please wait, this may take a minute...\n")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', *missing_packages])
        print("\n[SUCCESS] All missing libraries have been installed!")
    except Exception as e:
        print(f"\n[ERROR] Installation failed: {e}")
        sys.exit(1)
else:
    print("\n[SUCCESS] Your environment is 100% ready. No installations needed.")

print("\n--- YOU ARE READY TO BUILD THE SOFTWARE PIPELINE ---")