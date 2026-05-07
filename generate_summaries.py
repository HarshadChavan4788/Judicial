import pandas as pd
import json
import os

# ===============================
# 📂 INPUT / OUTPUT
# ===============================
INPUT_FOLDER = os.path.expanduser("~/Desktop/case_exports")
OUTPUT_FILE = os.path.expanduser("~/Desktop/ai_summaries_batch.json")

# ===============================
# 🧠 CLEAN SUMMARY GENERATOR
# ===============================
def generate_summary(text):

    if not text or str(text).lower() == "nan":
        return "No content available."

    text = str(text).replace("\n", " ").strip()

    # Split into sentences
    parts = text.split(". ")

    facts = parts[0][:200] if len(parts) > 0 else ""
    issue = parts[1][:200] if len(parts) > 1 else ""
    decision = parts[2][:200] if len(parts) > 2 else ""

    return f"""Facts: {facts}

Issue: {issue}

Decision: {decision}""".strip()


# ===============================
# 📥 LOAD ALL FILES
# ===============================
all_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith(".csv")]
all_files.sort()

print(f"📁 Total CSV files: {len(all_files)}")

all_data = []
total_processed = 0

# ===============================
# 🔄 PROCESS ALL FILES (NO LIMIT)
# ===============================
for file in all_files:

    file_path = os.path.join(INPUT_FOLDER, file)
    print(f"\n📄 Processing: {file}")

    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"❌ Failed to read {file}: {e}")
        continue

    for _, row in df.iterrows():

        try:
            case_id = int(row["id"])
            text = row.get("full_text", "")

            summary = generate_summary(text)

            all_data.append({
                "id": case_id,
                "ai_summary": summary
            })

            total_processed += 1

            # 🔥 Progress log every 100
            if total_processed % 100 == 0:
                print(f"✅ Processed {total_processed} cases")

        except Exception as e:
            print(f"⚠ Skipped row due to error: {e}")
            continue


# ===============================
# 💾 SAVE JSON
# ===============================
try:
    with open(OUTPUT_FILE, "w") as f:
        json.dump(all_data, f, indent=2)

    print("\n🎉 DONE!")
    print(f"📊 Total processed: {total_processed}")
    print(f"💾 Saved to: {OUTPUT_FILE}")

except Exception as e:
    print(f"❌ Failed to save JSON: {e}")