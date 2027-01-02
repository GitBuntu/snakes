# Trivy: Local Ubuntu Setup

[Trivy](https://github.com/aquasecurity/trivy) is an open-source security
scanner. This guide installs its CLI on Ubuntu and scans the Lab 1 FastAPI
container image locally. It does not require a CI pipeline or running lab
containers.

Run the commands below from the **repository root**. The installation changes
system APT configuration and requires administrator permission. Internet
access is needed for installation and the initial vulnerability database
download.

## 1. Install Trivy

The [installer](./trivy.sh) follows Trivy's
[official Ubuntu repository instructions](https://trivy.dev/docs/latest/getting-started/installation/#debianubuntu-official).
It installs prerequisites, adds the repository signing key and source,
updates APT, and installs Trivy.

Check whether the Trivy repository is already listed:

```bash
grep -Ril 'aquasecurity.github.io/trivy-repo' /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null
```

No output means no matching entry was found in the readable locations
checked. If an entry is found, review the existing configuration before
proceeding.

Make the script accessible only to your user and run it:

```bash
chmod 700 trivy.sh
./trivy.sh
```

The script uses `sudo -A`, which requires a configured sudo askpass helper
when authentication is needed. It reports an existing Trivy installation
and exits. If Trivy is not available but its APT source or keyring already
exists, it stops rather than overwriting the configuration.

Verify the installation:

```bash
trivy --version
```

## 2. Check the Lab 1 image

```bash
podman image inspect localhost/lab1-fastapi:0.1.0 --format '{{.Id}}'
```

The command prints the image ID if the image is available locally. If the
image is not known, build it using the [Lab 1 README](./llm-red-teaming/ai-lab/lab1/README.md)
before scanning. The image is configured in
[Lab 1's Compose file](./llm-red-teaming/ai-lab/lab1/compose.yaml).

## 3. Check the Podman socket

```bash
systemctl --user is-active podman.socket
```

If it reports `inactive`, start the socket for the current session and
repeat the check:

```bash
systemctl --user start podman.socket
systemctl --user is-active podman.socket
```

The check should report `active`. See Trivy's
[Podman image-scanning instructions](https://trivy.dev/docs/latest/guide/target/container_image/#podman)
for socket configuration and alternatives.

## 4. Download the vulnerability database

```bash
trivy image --download-db-only
```

This downloads the database without scanning an image. By default, Trivy
stores it under `~/.cache/trivy/db/`; a custom cache configuration can change
that location. Trivy reuses and updates its cache for later scans. See
[Trivy's database documentation](https://trivy.dev/docs/latest/guide/configuration/db/).

## 5. Scan the Lab 1 FastAPI image

Display high and critical vulnerability results in the terminal:

```bash
trivy image --image-src podman --scanners vuln --severity HIGH,CRITICAL localhost/lab1-fastapi:0.1.0
```

The `--image-src podman` option restricts image lookup to local Podman rather
than falling back to a registry. The image must exist locally, but its
container does not need to be running.

To save the same report format in Lab 1 instead:

```bash
trivy image --image-src podman --scanners vuln --severity HIGH,CRITICAL \
  --output llm-red-teaming/ai-lab/lab1/trivy-fastapi-report.txt \
  localhost/lab1-fastapi:0.1.0
```

The report is written to the file rather than displayed in the terminal;
Trivy may still display progress or errors. Running this command again with
the same output path overwrites the report. Review reports before committing
or sharing them, since they disclose information about the image and its
dependencies.

Reported vulnerabilities are leads for triage, not proof that each is
exploitable in this lab. The severity filter excludes findings below high.
