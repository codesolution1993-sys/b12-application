import os
import sys
import json
import hmac
import hashlib
import requests
from datetime import datetime, timezone

# Required environment variables:
# NAME: Applicant's name
# EMAIL: Applicant's email
# RESUME_LINK: Link to resume (PDF, HTML, LinkedIn, etc.)
# REPOSITORY_LINK: Link to repository being submitted
# ACTION_RUN_LINK: Link to this GitHub Actions or CI run

# Signing secret
SIGNING_SECRET = os.environ.get("B12_SIGNING_SECRET", "hello-there-from-b12")
POST_URL = "https://b12.io/apply/submission"

def get_env(var):
    val = os.environ.get(var)
    if not val:
        print(f"Environment variable '{var}' is required", file=sys.stderr)
        sys.exit(1)
    return val

def main():
    timestamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

    data = {
        "timestamp": timestamp,
        "name": get_env("NAME"),
        "email": get_env("EMAIL"),
        "resume_link": get_env("RESUME_LINK"),
        "repository_link": get_env("REPOSITORY_LINK"),
        "action_run_link": get_env("ACTION_RUN_LINK"),
    }

    # Compact, sorted JSON, UTF-8 encoded
    json_body = json.dumps(
        data,
        separators=(",", ":"),
        sort_keys=True,
        ensure_ascii=False,
    ).encode('utf-8')

    # Create the HMAC-SHA256 signature
    signature = hmac.new(
        SIGNING_SECRET.encode('utf-8'),
        json_body,
        hashlib.sha256
    ).hexdigest()

    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "X-Signature-256": f"sha256={signature}",
        "Referer": "https://b12.io",
    }

    try:
        response = requests.post(POST_URL, headers=headers, data=json_body, timeout=10)
    except Exception as exc:
        print(f"Error posting to B12: {exc}", file=sys.stderr)
        sys.exit(1)

    if response.status_code == 200:
        try:
            resp_json = response.json()
        except Exception:
            print(f"Failed to parse JSON response: {response.text}", file=sys.stderr)
            sys.exit(1)
        if resp_json.get("success") and resp_json.get("receipt"):
            print(resp_json["receipt"])
            sys.exit(0)
        else:
            print(f"POST succeeded but no receipt.\nResponse: {response.text}", file=sys.stderr)
            sys.exit(1)
    else:
        print(f"POST failed ({response.status_code}): {response.text}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()