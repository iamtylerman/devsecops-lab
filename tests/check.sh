#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/scripts"
python3 -m unittest discover -s tests
for file in playbooks/*.yml; do
    ansible-playbook -i localhost, --syntax-check "$file"
done
ansible-lint --offline --strict playbooks/*.yml
shellcheck scripts/*.sh tests/check.sh
ruff check --isolated scripts tests
bandit -q -r scripts
python3 tests/integration.py
