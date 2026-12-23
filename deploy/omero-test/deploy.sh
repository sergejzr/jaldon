#!/usr/bin/env bash
set -euo pipefail
readonly DEPLOY_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly REPO_ROOT="$(cd -- "$DEPLOY_DIR/../.." && pwd)"
readonly VAULT_FILE=/home/szerr/.vault/ansible-deploy/131.220.213.9/deploy-access.yml
readonly VAULT_PASSWORD_FILE=/home/szerr/.vault/anyai/password
[[ -r "$DEPLOY_DIR/.env" ]] || { echo 'Prepare deploy/omero-test/.env first.' >&2; exit 2; }
[[ -r "$VAULT_FILE" && -r "$VAULT_PASSWORD_FILE" ]] || { echo 'Protected Ansible Vault access files unavailable.' >&2; exit 2; }
export ANSIBLE_CONFIG="$DEPLOY_DIR/ansible.cfg"
ansible-playbook "$DEPLOY_DIR/deploy.yml" --limit omero_test \
  --extra-vars "@${VAULT_FILE}" \
  --vault-password-file "$VAULT_PASSWORD_FILE" \
  -e "starpon_repo_root=$REPO_ROOT"
