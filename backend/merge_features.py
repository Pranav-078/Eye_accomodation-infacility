# merge_features.py
import pandas as pd
import argparse, os

p = argparse.ArgumentParser()
p.add_argument("--real", default="features.csv")
p.add_argument("--synthetic", default="features_synthetic.csv")
p.add_argument("--out", default="features_combined.csv")
args = p.parse_args()

real_df = pd.read_csv(args.real) if os.path.exists(args.real) else pd.DataFrame()
synth_df = pd.read_csv(args.synthetic) if os.path.exists(args.synthetic) else pd.DataFrame()
if real_df.empty:
    print("No real features found.")
combined = pd.concat([real_df, synth_df], ignore_index=True)
combined = combined.sample(frac=1, random_state=42).reset_index(drop=True)
combined.to_csv(args.out, index=False)
print("Wrote", args.out, "with", len(combined), "rows")
