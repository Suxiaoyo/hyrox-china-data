import re
import json
import math
import subprocess
import time

URLS = {
    "men": ("https://www.hyresult.com/ranking/s8-2025-shenzhen-hyrox-men", 928),
    "women": ("https://www.hyresult.com/ranking/s8-2025-shenzhen-hyrox-women", 461),
    "pro_men": ("https://www.hyresult.com/ranking/s8-2025-shenzhen-hyrox-pro-men", 285),
    "pro_women": ("https://www.hyresult.com/ranking/s8-2025-shenzhen-hyrox-pro-women", 83),
}

PATTERN = re.compile(r'data-variant="division"[^>]*>([^<]+)</span></td><td class="p-2 font-mono text-right">([^<]+)</td>')

def time_to_seconds(t):
    parts = t.split(':')
    if len(parts) == 2:
        return int(parts[0]) * 60 + int(parts[1])
    elif len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    return 999999

def fetch_page(base_url, page):
    url = base_url if page == 1 else f"{base_url}?p={page}"
    result = subprocess.run(['curl', '-s', url], capture_output=True, text=True, timeout=30)
    html = result.stdout
    matches = PATTERN.findall(html)
    return [(ag, t) for ag, t in matches]

results = {}

for category, (base_url, total) in URLS.items():
    pages = math.ceil(total / 100)
    all_athletes = []
    
    for p in range(1, pages + 1):
        athletes = fetch_page(base_url, p)
        all_athletes.extend(athletes)
        print(f"  {category} page {p}/{pages}: {len(athletes)} athletes (total so far: {len(all_athletes)})")
        if p < pages:
            time.sleep(0.3)
    
    print(f"{category}: {len(all_athletes)} athletes fetched (expected ~{total})")
    
    # Group by age group
    ag_data = {}
    for ag, t in all_athletes:
        if ag not in ag_data:
            ag_data[ag] = []
        ag_data[ag].append((time_to_seconds(t), t))
    
    # Compute top 3 per AG
    category_result = {}
    for ag in sorted(ag_data.keys()):
        sorted_times = sorted(ag_data[ag], key=lambda x: x[0])
        top3 = {}
        for i, (secs, original) in enumerate(sorted_times[:3], 1):
            top3[str(i)] = original
        category_result[ag] = {
            **top3,
            "count": len(ag_data[ag])
        }
    
    results[category] = category_result

print()
print(json.dumps(results, indent=2, ensure_ascii=False))

with open('/Users/suxiaoyou/hyrox-data/shenzhen_s8_2025_ag_top3.json', 'w') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("\nSaved to /Users/suxiaoyou/hyrox-data/shenzhen_s8_2025_ag_top3.json")
