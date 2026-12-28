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
    search_url = f"{endpoint}/{quote(search_name, safe='')}"

    payload = {
        "name": search_name,
        "search": spl_text,
        "is_scheduled": "1",
        "cron_schedule": "*/10 * * * *",
        "dispatch.earliest_time": "-15m",
        "dispatch.latest_time": "now",
        "alert.track": "1",
    }

    # Check whether the saved search already exists
    check = requests.get(
        search_url,
        headers=headers,
        params={"output_mode": "json"},
        verify=verify,
        timeout=30,
    )

    if check.status_code == 200:
        # Update existing saved search
        payload.pop("name")
        resp = requests.post(
            search_url,
            headers=headers,
            data=payload,
            params={"output_mode": "json"},
            verify=verify,
            timeout=30,
        )
        action = "UPDATED"

    elif check.status_code == 404:
        # Create new saved search
        resp = requests.post(
            endpoint,
            headers=headers,
            data=payload,
            params={"output_mode": "json"},
            verify=verify,
            timeout=30,
        )
        action = "CREATED"

    else:
        raise RuntimeError(
            f"Could not check saved search '{search_name}': "
            f"HTTP {check.status_code}: {check.text}"
        )

    if not resp.ok:
        raise RuntimeError(
            f"Failed to {action.lower()} '{search_name}': "
            f"HTTP {resp.status_code}: {resp.text}"
        )

    print(f"[{action}] {search_name}")
