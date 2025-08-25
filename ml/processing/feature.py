import pandas as pd
import numpy as np

# Load raw merged dataset, parsing 'time' and converting to a timezone-aware format (UTC)
raw_df = pd.read_csv("merged_with_xray.csv", parse_dates=["time"], low_memory=False)

# FIX: Add `errors='coerce'` to handle unparseable datetime values and convert them to NaT
raw_df["time"] = pd.to_datetime(raw_df["time"], utc=True, errors='coerce')

# Initialize new columns with a consistent, timezone-aware datetime type
raw_df["flare_class"] = None
raw_df["flare_active"] = False
raw_df["flare_peak"] = False

# FIX: Initialize 'flare_peaktime' with a UTC-aware datetime dtype to prevent FutureWarnings
raw_df["flare_peaktime"] = pd.Series(dtype='datetime64[ns, UTC]')

raw_df["flare_id"] = None

# --- FEATURE ENGINEERING ---
# Create new features from existing data to improve model performance.

# Proton Flux Ratios:
# The ratio of different proton energy channels can be more informative than raw values.
# Add a small epsilon to the denominator to avoid division by zero errors.
epsilon = 1e-9
raw_df["proton_flux_ratio_p1_p2"] = raw_df["epead_proton_flux_p1"] / (raw_df["epead_proton_flux_p2"] + epsilon)
raw_df["proton_flux_ratio_p2_p3"] = raw_df["epead_proton_flux_p2"] / (raw_df["epead_proton_flux_p3"] + epsilon)

# Flux Derivatives (Rate of Change):
# Calculate the change in X-ray flux from one minute to the next.
# This is a strong signal for the onset or peak of a flare.
raw_df["xray_flux_long_diff"] = raw_df["xray_flux_long"].diff()
raw_df["xray_flux_short_diff"] = raw_df["xray_flux_short"].diff()

# Rolling Averages:
# Calculate the average X-ray flux over the past 5 minutes to capture trends.
raw_df["xray_flux_long_5min_avg"] = raw_df["xray_flux_long"].rolling(window=5, min_periods=1).mean()
raw_df["xray_flux_short_5min_avg"] = raw_df["xray_flux_short"].rolling(window=5, min_periods=1).mean()

# --- End of FEATURE ENGINEERING ---

# Load flare catalog and convert its datetime columns to UTC as well
flare_df = pd.read_csv("nasa_donki_flares_3_years_fixed.csv", parse_dates=["beginTime", "peakTime", "endTime"])
flare_df["beginTime"] = pd.to_datetime(flare_df["beginTime"], utc=True)
flare_df["peakTime"] = pd.to_datetime(flare_df["peakTime"], utc=True)
flare_df["endTime"] = pd.to_datetime(flare_df["endTime"], utc=True)

# Labeling loop
for idx, flare in flare_df.iterrows():
    begin = flare["beginTime"]
    peak = flare["peakTime"]
    end = flare["endTime"]

    # Skip if begin or peak missing
    if pd.isna(begin) or pd.isna(peak):
        continue

    # If end missing, give 2-hour window after peak
    if pd.isna(end):
        end = peak + pd.Timedelta(hours=2)

    # Sanity check: end must be after begin
    if end < begin:
        continue

    # Select rows within flare window
    # The comparison is now valid because all datetimes are UTC
    mask = (raw_df["time"] >= begin) & (raw_df["time"] <= end)

    # Apply labels
    raw_df.loc[mask, "flare_class"] = flare.get("classType", None)
    raw_df.loc[mask, "flare_active"] = True
    # Assignment to the now-compatible column will not trigger a warning
    raw_df.loc[mask, "flare_peaktime"] = peak
    raw_df.loc[mask, "flare_id"] = idx + 1

    # Mark exact peak row
    raw_df.loc[raw_df["time"] == peak, "flare_peak"] = True

# Save labeled dataset to the new filename
raw_df.to_csv("labeled.csv", index=False)

# --- Sanity check report ---
report = (
    raw_df.dropna(subset=["flare_id"])
    .groupby("flare_id")
    .agg(
        flare_class=("flare_class", "first"),
        start=("time", "min"),
        end=("time", "max"),
        peak=("flare_peaktime", "first"),
        rows=("time", "count"),
    )
)
report.to_csv("final_labeled_dataset.csv")
print("✅ Labeling complete. Labeled dataset: labeled.csv")
print("📊 Report saved: final_labeled_dataset.csv")
