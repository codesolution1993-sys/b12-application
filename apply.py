import os
import json
import hmac
import hashlib
import requests
from datetime import datetime, timezone

def main():
    # 1. Gather dynamic environment variables from 

    repo_url = f"{os.getenv('GITHUB_SERVER_URL')}/{os.getenv('GITHUB_REPOSITORY')}"
    run_id = os.getenv('GITHUB_RUN_ID')
    
    # 2. Define the payload
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace("+00:00", "Z"),
        "name": "Your Name",
        "email": "your-email@example.com",
        "resume_link": "https://your-resume-link.com",
        "repository_link": repo_url,
        "action_run_link": f"{repo_url}/actions/runs/{run_id}"
    }

    # 3. Canonicalize JSON: Sort keys alphabetically and remove whitespace
    # separators=(',', ':') removes the default space after commas and colons
    json_bytes = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('utf-8')

    # 4. Generate HMAC-SHA256 Signature
    secret = "hello-there-from-b12"
    signature = hmac.new(secret.encode('utf-8'), json_bytes, hashlib.sha256).hexdigest()

    # 5. Submit the POST request
    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={signature}"
    }
    
    response = requests.post("https://b12.io", data=json_bytes, headers=headers)

    # 6. Output the receipt for your submission
    if response.status_code == 200:
        print(f"Submission Successful! Receipt: {response.json().get('receipt')}")
    else:
        print(f"Failed: {response.status_code} - {response.text}")
        exit(1)

if __name__ == "__main__":
    main()
