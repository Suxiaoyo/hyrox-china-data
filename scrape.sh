#!/bin/bash
SESSION="hyrox"
OUTDIR="/Users/suxiaoyou/hyrox-data"
RESULT_FILE="$OUTDIR/results.jsonl"
> "$RESULT_FILE"

extract_top3() {
    agent-browser eval '
    var t = document.querySelector("table");
    var rows = t.querySelectorAll("tbody tr");
    var first3 = [...rows].slice(0,3).map(function(r) {
        var c = [...r.querySelectorAll("td")];
        return {a: c[4].textContent.trim(), t: c[5].textContent.trim()};
    });
    var total = rows.length;
    JSON.stringify({top3: first3, total: total});
    ' --session "$SESSION" 2>&1
}

# For each category URL:
# 1. Open page
# 2. Get AG options from snapshot
# 3. For each AG, select it, extract top 3

process_category() {
    local cat_name="$1"
    local url="$2"

    echo "=== Processing $cat_name ==="
    agent-browser open "$url" --session "$SESSION" > /dev/null 2>&1
    agent-browser wait 2000 --session "$SESSION" > /dev/null 2>&1

    # Get AG combobox ref
    local snap=$(agent-browser snapshot --session "$SESSION" 2>&1)
    local ag_ref=$(echo "$snap" | grep -o 'combobox \[ref=e[0-9]*\].*All AGs' | grep -o 'ref=e[0-9]*' | sed 's/ref=//')

    if [ -z "$ag_ref" ]; then
        echo "  ERROR: Could not find AG combobox"
        return
    fi
    echo "  AG combobox ref: $ag_ref"

    # Click to open AG dropdown
    agent-browser click "@$ag_ref" --session "$SESSION" > /dev/null 2>&1
    agent-browser wait 500 --session "$SESSION" > /dev/null 2>&1

    # Get all AG options
    local snap2=$(agent-browser snapshot --session "$SESSION" 2>&1)

    # Parse options: extract "AG_NAME (count)" and ref
    local options=$(echo "$snap2" | grep 'option "' | grep -v 'All AGs' | grep -v 'selected')

    # Close dropdown
    agent-browser press Escape --session "$SESSION" > /dev/null 2>&1
    agent-browser wait 300 --session "$SESSION" > /dev/null 2>&1

    echo "$options" | while IFS= read -r line; do
        # Extract AG name (e.g., "25-29"), count, and ref
        local ag_text=$(echo "$line" | grep -o '"[^"]*"' | head -1 | tr -d '"')
        local ref=$(echo "$line" | grep -o 'ref=e[0-9]*' | sed 's/ref=//')
        local ag_name=$(echo "$ag_text" | sed 's/ (.*//')
        local count=$(echo "$ag_text" | grep -o '([0-9]*)' | tr -d '()')

        if [ -z "$ref" ] || [ -z "$ag_name" ]; then
            continue
        fi

        echo "  Processing AG: $ag_name (count=$count, ref=$ref)"

        # Click AG combobox to open
        local snap3=$(agent-browser snapshot --session "$SESSION" 2>&1)
        local current_ag_ref=$(echo "$snap3" | grep -E 'combobox.*All AGs|combobox.*[0-9]+-[0-9]+' | head -1 | grep -o 'ref=e[0-9]*' | sed 's/ref=//')

        if [ -z "$current_ag_ref" ]; then
            echo "    ERROR: Could not find AG combobox for $ag_name"
            continue
        fi

        agent-browser click "@$current_ag_ref" --session "$SESSION" > /dev/null 2>&1
        agent-browser wait 500 --session "$SESSION" > /dev/null 2>&1

        # Find option ref for this AG in the now-open dropdown
        local snap4=$(agent-browser snapshot --session "$SESSION" 2>&1)
        local opt_ref=$(echo "$snap4" | grep "option.*$ag_name" | head -1 | grep -o 'ref=e[0-9]*' | sed 's/ref=//')

        if [ -z "$opt_ref" ]; then
            echo "    ERROR: Could not find option ref for $ag_name"
            agent-browser press Escape --session "$SESSION" > /dev/null 2>&1
            continue
        fi

        agent-browser click "@$opt_ref" --session "$SESSION" > /dev/null 2>&1
        agent-browser wait 1500 --session "$SESSION" > /dev/null 2>&1

        # Extract top 3
        local data=$(extract_top3)
        echo "$cat_name|$ag_name|$count|$data" >> "$RESULT_FILE"
        echo "    Data: $data"
    done
}

process_category "men" "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-men"
process_category "women" "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-women"
process_category "pro_men" "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-pro-men"
process_category "pro_women" "https://www.hyresult.com/ranking/s8-2025-hong-kong-hyrox-pro-women"

echo ""
echo "Done! Results in $RESULT_FILE"
