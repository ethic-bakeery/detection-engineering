#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from urllib.parse import quote
import requests

base_url = os.environ["SPLUNK_URL"].rstrip("/")
token = os.environ["SPLUNK_TOKEN"]
verify = os.environ.get("SPLUNK_VERIFY_TLS", "true").lower() == "true"

headers = {"Authorization": f"Bearer {token}"}
endpoint = f"{base_url}/servicesNS/admin/search/saved/searches"

for arg in sys.argv[1:]:
    spl_path = Path(arg)
    spl_text = spl_path.read_text(encoding="utf-8").strip()
    if not spl_text:
        continue

    search_name = f"DaC - {spl_path.stem}"
    payload = {
        "name": search_name,
        "search": spl_text,
        "is_scheduled": "1",
        "cron_schedule": "*/10 * * * *",
        "dispatch.earliest_time": "-15m",
        "dispatch.latest_time": "now",
        "alert.track": "1",
    }

    resp = requests.post(endpoint, headers=headers, data=payload, verify=verify, timeout=30)
    if resp.status_code == 409:
        update_url = f"{endpoint}/{quote(search_name, safe='')}"
        resp = requests.post(update_url, headers=headers, data=payload, verify=verify, timeout=30)
    resp.raise_for_status()
    print(f"[DEPLOYED] {search_name}")
