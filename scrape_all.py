#!/usr/bin/env python3
"""Scrape HYROX HK S8 2025 AG top 3 using AG filter dropdown."""
import subprocess
import json
import re
import os

SESSION = "hyrox"
OUTDIR = "/Users/suxiaoyou/hyrox-data"

CATEGORIES = [
    ("men", "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-men"),
    ("women", "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-women"),
    ("pro_men", "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-pro-men"),
    ("pro_women", "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-pro-women"),
]


def run(args, timeout=60):
    r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip(), r.returncode


def ab_eval(js):
    out, _ = run(["agent-browser", "eval", js, "--session", SESSION])
    if out.startswith('"') and out.endswith('"'):
        try:
            out = json.loads(out)
        except:
            pass
    try:
        return json.loads(out)
    except:
        return out


def ab_snapshot():
    out, _ = run(["agent-browser", "snapshot", "--session", SESSION])
    return out


def ab_click(ref):
    out, rc = run(["agent-browser", "click", ref, "--session", SESSION])
    return rc == 0


def ab_wait(ms):
    run(["agent-browser", "wait", str(ms), "--session", SESSION])


def ab_open(url):
    run(["agent-browser", "open", url, "--session", SESSION])
    ab_wait(2500)


def open_ag_dropdown():
    """Open AG dropdown using JS click (works from subprocess)."""
    result = ab_eval("""
        (function(){
            var combos = document.querySelectorAll('[role=combobox]');
            if(combos.length > 0) { combos[0].click(); return 'ok'; }
            return 'no combo';
        })()
    """)
    ab_wait(500)
    return result == "ok"


def get_option_refs_from_snapshot():
    """Get AG option refs from current snapshot (dropdown should be open)."""
    snap = ab_snapshot()
    options = []
    for line in snap.split('\n'):
        m = re.search(r'option "(.*?)" \[ref=(\w+)\]', line)
        if m:
            text = m.group(1)
            ref = m.group(2)
            if text == "All AGs":
                options.append(("All AGs", 0, ref))
            else:
                pm = re.match(r'(.+?)\s*\((\d+)\)', text)
                if pm:
                    options.append((pm.group(1), int(pm.group(2)), ref))
    return options


def extract_top3():
    """Extract top 3 athletes from current table view."""
    return ab_eval('''(function(){var t=document.querySelector("table");if(!t)return{e:1};var r=t.querySelectorAll("tbody tr");var d=[...r].slice(0,3).map(function(r){var c=[...r.querySelectorAll("td")];return{a:c[4].textContent.trim(),t:c[5].textContent.trim()}});return{top3:d,total:r.length}})()''')


def scrape_category(name, url):
    print(f"\n=== {name} ===", flush=True)
    ab_open(url)

    # Open AG dropdown with JS
    if not open_ag_dropdown():
        print("  ERROR: Could not open AG dropdown", flush=True)
        return {}

    # Get all AG options
    options = get_option_refs_from_snapshot()
    ag_options = [(n, c, r) for n, c, r in options if n != "All AGs"]
    print(f"  Found {len(ag_options)} AGs: {[(n, c) for n, c, _ in ag_options]}", flush=True)

    # Close dropdown
    ab_eval("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));'ok'")
    ab_wait(300)

    result = {}

    for ag_name, count, _ in ag_options:
        # Open dropdown again (refs change each time)
        if not open_ag_dropdown():
            print(f"  ERROR: Could not open AG dropdown for {ag_name}", flush=True)
            continue

        # Get fresh refs
        current_options = get_option_refs_from_snapshot()
        target_ref = None
        for n, c, r in current_options:
            if n == ag_name:
                target_ref = r
                break

        if not target_ref:
            print(f"  ERROR: Could not find ref for {ag_name}", flush=True)
            ab_eval("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));'ok'")
            continue

        # Click the option using native agent-browser click
        ok = ab_click(f"@{target_ref}")
        if not ok:
            print(f"  ERROR: Click failed for {ag_name} @{target_ref}", flush=True)
            continue

        ab_wait(1500)

        # Extract top 3
        data = extract_top3()
        if isinstance(data, str) or not isinstance(data, dict) or "e" in data:
            print(f"  ERROR extracting {ag_name}: {data}", flush=True)
            continue

        top3 = data.get("top3", [])
        total = data.get("total", 0)

        entry = {"count": count if count > 0 else total}
        for i, athlete in enumerate(top3[:3]):
            entry[str(i + 1)] = athlete["t"]

        result[ag_name] = entry
        print(f"  {ag_name}: count={entry['count']}, top3={[a['t'] for a in top3[:3]]}", flush=True)

    return result


def main():
    report = {}
    for name, url in CATEGORIES:
        report[name] = scrape_category(name, url)

    with open(os.path.join(OUTDIR, "ag_top3_report.json"), "w") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("\n\n" + "=" * 60)
    print("AG TOP 3 REPORT")
    print("=" * 60)
    print(json.dumps(report, indent=2, ensure_ascii=False))

    print("\n\nSummary:")
    for name in report:
        total = sum(v["count"] for v in report[name].values())
        print(f"  {name}: {total} athletes, {len(report[name])} age groups")


if __name__ == "__main__":
    main()
