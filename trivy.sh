#!/bin/bash

set -euo pipefail

if command -v trivy >/dev/null 2>&1; then
    echo "Trivy is already available:"
    trivy --version
    exit 0
fi

repository="https://aquasecurity.github.io/trivy-repo/deb"
keyring="/usr/share/keyrings/trivy.gpg"
source_file="/etc/apt/sources.list.d/trivy.list"

if existing=$(grep -R -l -F --include='*.list' --include='*.sources' "$repository" /etc/apt); then
    echo "A Trivy repository entry already exists:"
    echo "$existing"
    echo "Review the existing configuration before installing Trivy."
    exit 1
else
    status=$?
    if [ "$status" -ne 1 ]; then
        echo "Failed to check existing APT repository configuration." >&2
        exit "$status"
    fi
fi

if [ -e "$keyring" ] || [ -e "$source_file" ]; then
    echo "The Trivy keyring or source file already exists; refusing to overwrite it." >&2
    exit 1
fi

sudo -A apt-get install wget gnupg

temporary_key=$(mktemp)
trap 'rm -f -- "$temporary_key"' EXIT
wget -qO - "$repository/public.key" | gpg --dearmor --yes --output "$temporary_key"

sudo -A install -m 0644 "$temporary_key" "$keyring"
echo "deb [signed-by=$keyring] $repository generic main" | sudo -A tee "$source_file" > /dev/null
sudo -A apt-get update
sudo -A apt-get install trivy

trivy --version
