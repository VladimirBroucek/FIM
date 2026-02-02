import hashlib
import os
import time

# --- Configuration ---
PATH_TO_WATCH_DIR = "./watch_folder"
PATH_TO_BASELINE = "baseline.txt"

def calculate_hash(file_path):
    """Calculate SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()
    
def create_baseline():
    """Create a baseline of file hashes in the watch directory."""
    with open(PATH_TO_BASELINE, "w") as baseline_file:
        for root, _, files in os.walk(PATH_TO_WATCH_DIR):
            for file in files:
                file_path = os.path.join(root, file)
                file_hash = calculate_hash(file_path)
                baseline_file.write(f"{file_path},{file_hash}\n")
    print("Baseline created.")

def load_baseline():
    """Load the baseline from the baseline file."""
    baseline = {}
    if os.path.exists(PATH_TO_BASELINE):
        with open(PATH_TO_BASELINE, "r") as baseline_file:
            for line in baseline_file:
                file_path, file_hash = line.strip().split("|", 1)
                baseline[file_path] = file_hash
    return baseline

def monitor_changes():
    """Monitor the watch directory for changes."""
    baseline = load_baseline()
    while True:
        current_files = {}
        for root, _, files in os.walk(PATH_TO_WATCH_DIR):
            for file in files:
                file_path = os.path.join(root, file)
                file_hash = calculate_hash(file_path)
                current_files[file_path] = file_hash
                
                if file_path not in baseline:
                    print(f"New file detected: {file_path}")
                elif baseline[file_path] != file_hash:
                    print(f"File modified: {file_path}")
        
        for file_path in baseline:
            if file_path not in current_files:
                print(f"File deleted: {file_path}")
        
        baseline = current_files
        time.sleep(10)  # Check every 10 seconds

def main():
    print("Welcome to the File Integrity Monitor")
    print("Options: 1 = Create Baseline, 2 = Monitor Changes")
    choice = input("Enter your choice: ")

    if choice == "1":
        create_baseline()
    elif choice == "2":
        monitor_changes() 
    else:
        print("Invalid choice. Exiting.")

if __name__ == "__main__":
    main()