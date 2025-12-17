#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
TF_DIR="$REPO_DIR/infra/terraform"
ANS_DIR="$REPO_DIR/infra/ansible"

ANSIBLE_USER="azureuser"
SSH_KEY="${SSH_KEY:-$HOME/.ssh/id_rsa}"

echo "== Déploiement Projet DevOps (Niveau 2) =="

command -v az >/dev/null || { echo "Azure CLI manquant"; exit 1; }
command -v terraform >/dev/null || { echo "Terraform manquant"; exit 1; }
command -v ansible >/dev/null || { echo "Ansible manquant"; exit 1; }

az account show >/dev/null 2>&1 || {
  echo "Connecte-toi à Azure : az login --use-device-code"
  exit 1
}

export ARM_SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
export ARM_TENANT_ID="$(az account show --query tenantId -o tsv)"

pushd "$TF_DIR" >/dev/null
terraform init -upgrade
terraform apply -auto-approve
IP="$(terraform output -raw public_ip)"
popd >/dev/null

echo "VM prête : $IP"

for i in {1..20}; do
  if ssh -o StrictHostKeyChecking=accept-new -i "$SSH_KEY" \
     "$ANSIBLE_USER@$IP" "echo ok" >/dev/null 2>&1; then
    break
  fi
  sleep 5
done

pushd "$ANS_DIR" >/dev/null
cat > inventory.ini <<INV
[vm]
$IP ansible_user=$ANSIBLE_USER ansible_ssh_private_key_file=$SSH_KEY
INV

ansible -i inventory.ini -m ping all
ansible-playbook -i inventory.ini site.yml
popd >/dev/null

echo "Déploiement terminé"
echo "➡ http://$IP/"
echo "➡ http://$IP/items"
