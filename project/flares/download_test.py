from sunpy.net import Fido
from sunpy.net import attrs as a
from pathlib import Path
import pandas as pd
print("Starting download script...", flush=True)
folder = Path(__file__).resolve().parent

year = 1992

tstart = f"{year}/01/01"
tend = f"{year + 1}/01/01"

result = Fido.search(
    a.Time(tstart, tend),
    a.hek.EventType("FL"),
    a.hek.OBS.Observatory == "GOES"
)

hek_results = result["hek"]

columns = [
    "event_starttime",
    "event_peaktime",
    "event_endtime",
    "fl_goescls",
    "ar_noaanum"
]

df = hek_results[columns].to_pandas()

# Retain only events peaking during 1992
times = pd.to_datetime(df['event_peaktime'], errors='coerce')
df = df.loc[times.dt.year == year]

# Save separately from the original data
df.to_csv(folder / f"test.{year}.csv", index=False)

print("Total records:", len(df))
print("Exact duplicates:", df.duplicated().sum())

df = df.drop_duplicates()

print("Remaining records:", len(df))
print("Missing classifications:", df['fl_goescls'].isna().sum())

print(df.head())