# generate_synthetic_features.py
"""
Generate a small deterministic synthetic features_combined.csv if the extractor produced zero rows.
This helps demo the training / end-to-end pipeline when you don't have real extracted features.
It will NOT overwrite an existing features_combined.csv which already has rows.
"""

import os, csv, random, sys
HERE = os.path.dirname(__file__)
DATA_ROOT = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "features_combined.csv")

def file_list(folder):
    if not os.path.exists(folder): return []
    return [f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder,f))]

# if CSV exists and has rows, do nothing
if os.path.exists(OUT):
    with open(OUT, "r", encoding="utf-8") as f:
        lines = [l for l in f.readlines() if l.strip()]
    if len(lines) > 1:
        print("features_combined.csv already has data — leaving it unchanged.")
        sys.exit(0)

yes_files = file_list(os.path.join(DATA_ROOT, "YES"))
no_files  = file_list(os.path.join(DATA_ROOT, "NO"))

all_files = [(f,"YES") for f in yes_files] + [(f,"NO") for f in no_files]

if not all_files:
    print("No files found in data/YES or data/NO — please copy videos into these folders first.")
    sys.exit(1)

# deterministic seed so outputs don't change every run
random.seed(1234)

# choose feature names that your training expects (must match train_model features_to_vector if any)
# We'll use: mean_area, std_area, mean_intensity, std_intensity, area_change_rate
fieldnames = ["filename", "label", "mean_area", "std_area", "mean_intensity", "std_intensity", "area_change_rate"]

rows = []
for fname, label in all_files:
    # Generate synthetic features: YES = slightly different distribution
    if label == "YES":
        mean_area = random.uniform(100, 450)    # smaller mean area
        std_area  = random.uniform(80, 210)     # larger variability
        mean_i    = random.uniform(30, 90)
        std_i     = random.uniform(6, 24)
        rate      = random.uniform(0.05, 0.6)
    else:
        mean_area = random.uniform(350, 1100)   # normal larger pupil area
        std_area  = random.uniform(6, 120)
        mean_i    = random.uniform(60, 160)
        std_i     = random.uniform(2, 12)
        rate      = random.uniform(0.005, 0.15)
    rows.append({
        "filename": fname,
        "label": label,
        "mean_area": round(mean_area, 3),
        "std_area": round(std_area, 3),
        "mean_intensity": round(mean_i, 3),
        "std_intensity": round(std_i, 3),
        "area_change_rate": round(rate, 4)
    })

print(f"Writing {len(rows)} synthetic feature rows to {OUT}")
with open(OUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for r in rows:
        writer.writerow(r)

print("Done. You can now run: python train_model.py")
