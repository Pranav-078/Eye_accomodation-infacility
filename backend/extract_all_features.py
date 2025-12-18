# extract_all_features.py
import os
import pandas as pd
from compute_features import extract_features_from_image_or_video

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

YES_DIR = os.path.join(DATA_DIR, "YES")
NO_DIR = os.path.join(DATA_DIR, "NO")

OUT_YES = os.path.join(BASE_DIR, "YES_features.csv")
OUT_NO = os.path.join(BASE_DIR, "NO_features.csv")
OUT_COMBINED = os.path.join(BASE_DIR, "features_combined.csv")

ALLOWED_EXT = (".mp4", ".mov", ".avi", ".webm", ".jpg", ".jpeg", ".png")


def extract_from_folder(folder_path, label):
    rows = []

    if not os.path.exists(folder_path):
        print(f"❌ Folder missing: {folder_path}")
        return rows

    files = [f for f in os.listdir(folder_path) if f.lower().endswith(ALLOWED_EXT)]

    if not files:
        print(f"⚠️ No files found in {folder_path}")
        return rows

    print(f"\n▶ Processing {label} samples")

    for file in files:
        path = os.path.join(folder_path, file)
        try:
            features = extract_features_from_image_or_video(path)
            features["filename"] = file
            features["label"] = label
            rows.append(features)
            print(f"✅ {file}")
        except Exception as e:
            print(f"❌ Failed {file}: {e}")

    return rows


def main():
    print("\n==== START FEATURE EXTRACTION ====")

    yes_data = extract_from_folder(YES_DIR, "YES")
    no_data = extract_from_folder(NO_DIR, "NO")

    if not yes_data and not no_data:
        print("\n❌ No features extracted — check videos")
        return

    if yes_data:
        pd.DataFrame(yes_data).to_csv(OUT_YES, index=False)
        print(f"\n📁 Saved YES_features.csv")

    if no_data:
        pd.DataFrame(no_data).to_csv(OUT_NO, index=False)
        print(f"📁 Saved NO_features.csv")

    combined = yes_data + no_data
    pd.DataFrame(combined).to_csv(OUT_COMBINED, index=False)
    print(f"\n📊 Saved features_combined.csv")

    print("\n==== FEATURE EXTRACTION DONE ====")


if __name__ == "__main__":
    main()
