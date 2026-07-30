#!/usr/bin/env bash
set -euo pipefail

GMAIL_URL="${GMAIL_INTEGRATION_URL:-http://localhost:8001}"
ACCOUNT_EMAIL="${ACCOUNT_EMAIL:-demo@revreply.dev}"
FROM_ADDRESS="${FROM_ADDRESS:-prospect@example.com}"
SUBJECT="${SUBJECT:-Re: Your product}"
BODY="${BODY:-This looks interesting, sounds good — can we set up a meeting?}"

echo "Connecting mock account ${ACCOUNT_EMAIL}..."
curl -sf -X POST "${GMAIL_URL}/accounts/connect" \
  -H "Content-Type: application/json" \
  -d "{\"account_email\": \"${ACCOUNT_EMAIL}\"}" | python3 -m json.tool

echo "Simulating inbound email from ${FROM_ADDRESS}..."
curl -sf -X POST "${GMAIL_URL}/webhook/gmail/simulate" \
  -H "Content-Type: application/json" \
  -d "{\"account_email\": \"${ACCOUNT_EMAIL}\", \"from_address\": \"${FROM_ADDRESS}\", \"subject\": \"${SUBJECT}\", \"body\": \"${BODY}\"}" | python3 -m json.tool

echo
echo "Done. Watch it propagate with:"
echo "  docker compose logs -f gmail-integration interest-classification projection-state rules-engine draft-generator"
