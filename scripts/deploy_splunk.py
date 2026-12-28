
#!/usr/bin/env python3

import os
import sys
import glob
from pathlib import Path
from urllib.parse import quote

import requests
import urllib3

base_url = os.environ.get("SPLUNK_URL", "").rstrip("/")
token = os.environ.get("SPLUNK_TOKEN", "")
verify = os.environ.get("SPLUNK_VERIFY_TLS", "true").lower() == "true"

if not base_url or not token:
    sys.exit("[ERROR] SPLUNK_URL and SPLUNK_TOKEN must be configured.")

if not verify:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

headers = {
    "Authorization": f"Bearer {token}"
}

endpoint = f"{base_url}/servicesNS/admin/search/saved/searches"

session = requests.Session()
session.headers.update(headers)

success_count = 0
failure_count = 0
skipped_count = 0

files = []

for arg in sys.argv[1:]:
    matches = glob.glob(arg)

    if matches:
        files.extend(matches)
    elif Path(arg).is_file():
        files.append(arg)
    else:
        print(f"[WARNING] No matching file: {arg}")

files = sorted(set(files))

if not files:
    sys.exit("[ERROR] No SPL files found.")

for file_path in files:
    spl_path = Path(file_path)

    try:
        if not spl_path.is_file():
            raise FileNotFoundError(f"File not found: {spl_path}")

        spl_text = spl_path.read_text(encoding="utf-8").strip()

        if not spl_text:
            print(f"[SKIPPED] Empty SPL file: {spl_path.name}")
            skipped_count += 1
            continue

        search_name = f"DaC - {spl_path.stem}"
        search_url = f"{endpoint}/{quote(search_name, safe='')}"

        payload = {
            "search": spl_text,
            "is_scheduled": "1",
            "cron_schedule": "*/10 * * * *",
            "dispatch.earliest_time": "-15m",
            "dispatch.latest_time": "now",
            "alert.track": "1"
        }

        print(f"\n[DEPLOYING] {search_name}")

        check = session.get(
            search_url,
            params={"output_mode": "json"},
            verify=verify,
            timeout=30
        )

        print(f"[DEBUG] Existence check: HTTP {check.status_code}")

        if check.status_code == 200:
            resp = session.post(
                search_url,
                data=payload,
                params={"output_mode": "json"},
                verify=verify,
                timeout=30
            )
            action = "UPDATED"

        elif check.status_code == 404:
            create_payload = payload.copy()
            create_payload["name"] = search_name

            resp = session.post(
                endpoint,
                data=create_payload,
                params={"output_mode": "json"},
                verify=verify,
                timeout=30
            )
            action = "CREATED"

        else:
            raise RuntimeError(
                f"Could not check saved search.\n"
                f"HTTP {check.status_code}\n"
                f"Response: {check.text[:3000]}"
            )

        print(f"[DEBUG] Deployment response: HTTP {resp.status_code}")

        if not resp.ok:
            raise RuntimeError(
                f"Splunk rejected deployment.\n"
                f"HTTP {resp.status_code}\n"
                f"Response: {resp.text[:3000]}\n"
                f"Search: {search_name}"
            )

        print(f"[{action}] {search_name}")
        success_count += 1

    except requests.exceptions.RequestException as exc:
        failure_count += 1
        print(f"\n[FAILED] {spl_path.name}")
        print(f"Request error: {exc}")

    except Exception as exc:
        failure_count += 1
        print(f"\n[FAILED] {spl_path.name}")
        print(str(exc))

print("\n================================")
print("       DEPLOYMENT SUMMARY")
print("================================")
print(f"Successful: {success_count}")
print(f"Failed:     {failure_count}")
print(f"Skipped:    {skipped_count}")
print(f"Total:      {len(files)}")
print("================================")

if failure_count:
    sys.exit(1)

if success_count == 0:
    sys.exit("[ERROR] No rules were deployed successfully.")

sys.exit(0)
