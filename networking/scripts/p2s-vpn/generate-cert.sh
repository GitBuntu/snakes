#!/usr/bin/env bash
set -euo pipefail
umask 077

cert_dir="${HOME}/.p2s-vpn"
mkdir -p "$cert_dir"
chmod 700 "$cert_dir"

root_key="${cert_dir}/caKey.pem"
root_cert="${cert_dir}/caCert.pem"

if [[ -e "$root_key" || -e "$root_cert" ]]; then
    printf 'Refusing to overwrite existing certificate files in %s\n' "$cert_dir" >&2
    exit 1
fi

openssl genrsa -out "$root_key" 2048
openssl req -x509 -new -nodes -key "$root_key" -sha256 -days 3650 \
    -out "$root_cert" -subj "/CN=P2SRootCert"

printf 'Root certificate public data for Azure (copy this value):\n'
openssl x509 -in "$root_cert" -outform der | base64 -w0
printf '\n\nCertificate files saved in %s\n' "$cert_dir"
