#!/bin/bash

# This script is executed before a git push. It can be used to run tests, linters, or any other checks before allowing the push to proceed.
gitleaks dir --verbose --redact=100 --no-banner .