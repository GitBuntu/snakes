#!/bin/bash

packages=(
    "garak"
    "pyrit"
    "deepteam"
    "promptfoo"
)

missing=()
for pkg in "${packages[@]}"; do
    status=$(dpkg-query -W -f='${Status}\n' "$pkg" 2>/dev/null)

    if [ "$status" = "install ok installed" ]; then
        echo "Package $pkg is already installed."
    else
        echo "Package $pkg is not installed."
        missing+=("$pkg")
    fi
done

if [ ${#missing[@]} -eq 0 ]; then
    echo "All listed packages are already installed."
    exit 0
fi

echo
echo "Missing packages: ${missing[*]}"
read -r -p "Install these packages? (y/n): " answer
if [ "$answer" != "y" ] && [ "$answer" != "Y" ]; then
    echo "Installation cancelled."
    exit 0
fi

sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y "${missing[@]}"

sudo apt-get install -y python3 python3-pip python3-venv nodejs npm
python3 -m venv ~/.venvs/llm-security
source ~/.venvs/llm-security/bin/activate
python -m pip install --upgrade pip
python -m pip install garak pyrit deepteam