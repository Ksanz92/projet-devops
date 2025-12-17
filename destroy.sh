#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/infra/terraform"
terraform destroy -auto-approve
