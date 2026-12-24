#!/bin/bash

cd /home/christopher-govender/coderepos/snakes
mkdir -p llm-red-teaming/ai-lab/lab2
cd llm-red-teaming/ai-lab/lab2

python3 -m venv .venv
source .venv/bin/activate
python -m pip install "garak==0.18.0"

python -m pip show garak
python -m pip check
python -m garak --help