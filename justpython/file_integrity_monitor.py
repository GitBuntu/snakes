import argparse
import hashlib
import json
import logging
import os
from datetime import datetime, timezone


STATE_VERSION = 1
logger = logging.getLogger(__name__)

# Compute the SHA256 hash of a file
def compute_file_hash(file_path):
    """Compute the SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

# monitor_directory function to monitor a directory for changes
def monitor_directory(directory_path, state_file):
    if os.path.exists(state_file):
        with open(state_file, "r") as f:
            saved_state = json.load(f)
    else:
        saved_state = {}

    if saved_state.get("version") == STATE_VERSION:
        history = saved_state["history"]
        previous_state = history[-1]["files"] if history else {}
    else:
        # Treat the original flat path-to-hash format as the first snapshot.
        previous_state = saved_state
        history = []

    current_state = {}
    for root, _, files in os.walk(directory_path):
        for file in files:
            file_path = os.path.join(root, file)
            file_hash = compute_file_hash(file_path)
            current_state[file_path] = file_hash

    # Compare current state with previous state
    added_files = set(current_state.keys()) - set(previous_state.keys())
    removed_files = set(previous_state.keys()) - set(current_state.keys())
    modified_files = {file for file in current_state if file in previous_state and current_state[file] != previous_state[file]}

    for file in sorted(added_files):
        logger.info("Added file: %s", file)

    for file in sorted(removed_files):
        logger.info("Removed file: %s", file)

    for file in sorted(modified_files):
        logger.info("Modified file: %s", file)

    # Save the current state to the state file
    history.append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "files": current_state,
        }
    )
    with open(state_file, "w") as f:
        json.dump({"version": STATE_VERSION, "history": history}, f, indent=2)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Monitor a directory for file changes.")
    parser.add_argument("directory", help="Directory to monitor")
    parser.add_argument("state_file", help="Path to the JSON state file")
    args = parser.parse_args()
    monitor_directory(args.directory, args.state_file)

