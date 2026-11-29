# Vectors: Local Semantic Search

**Linux setup:** This lesson uses Bash and Linux virtual-environment commands. It has not been written for Windows or macOS.

Run these commands from the project root: `~/coderepos/snakes`. The dependencies are already installed, so skip step 3 unless setting up the environment again.

## 1. Activate the project environment

```bash
source .venv/bin/activate
```

What it does: Uses this project's isolated Python environment.

Expected output: `(.venv)` appears in your terminal prompt.

## 2. Preview dependencies before installing

```bash
.venv/bin/python -m pip install --dry-run -r justpython/requirements.txt
```

What it does: Checks which packages the requirements file would install without installing them.

Expected output: Pip lists any missing packages, or reports that everything is already satisfied.

## 3. Install the dependencies

```bash
.venv/bin/python -m pip install -r justpython/requirements.txt
```

What it does: Installs the packages listed in `justpython/requirements.txt` into `.venv`.

Expected output: A successful-install message, or a message that the requirements are already satisfied.

## 4. Check installed package versions

```bash
.venv/bin/python -m pip show sentence-transformers torch transformers
```

What it does: Displays details for the semantic-search packages installed in `.venv`.

Expected output: Each package's name, version, and location are shown.

## 5. Run the tests

```bash
.venv/bin/python -m unittest -v justpython.tests.test_vectors
```

What it does: Runs the vector-similarity and passage-ranking tests with each test name displayed.

Expected output: Five passing tests and a final `OK`.

## 6. Download the model to a specific directory

```bash
cd ~/coderepos/snakes
.venv/bin/python -c 'from huggingface_hub import snapshot_download; snapshot_download(repo_id="sentence-transformers/all-MiniLM-L6-v2", local_dir="/home/[path]/models/all-MiniLM-L6-v2")'
```

What it does: Downloads the model files from Hugging Face into `/home/[path]/models/all-MiniLM-L6-v2`.

Expected output: Download progress appears, and the model files are placed in that directory.

## 7. Search the example passages

```bash
.venv/bin/python justpython/vectors.py
```

What it does: Embeds your prompt and the example passages, then ranks passages by cosine similarity using the model in the chosen directory.

Expected output: A prompt asking what you want to search for, followed by the closest passages and their scores. The script loads only from `/home/[path]/models/all-MiniLM-L6-v2`; it will not download the model if that directory is missing or incomplete.
