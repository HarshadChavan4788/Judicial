import json

# 🔥 PASTE YOUR GENERATED DATA HERE
data = [
    (4651, "Facts: ..."),
    (4652, "Facts: ..."),
    # keep your tuples here
]

fixed = []

for case_id, summary in data:
    fixed.append({
        "id": case_id,
        "ai_summary": summary
    })

# 🔥 Save as proper JSON
with open("fixed.json", "w") as f:
    json.dump(fixed, f, indent=2)

print("✅ JSON fixed and saved as fixed.json")