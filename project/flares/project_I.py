import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

folder = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------------------
# Data Preparation
# ----------------------------------------------------------------------------------------

def load_data():
    # Read all files created by the download script into a DataFrame
    files = sorted((folder / 'data').glob('download.*.csv'))
    df = pd.concat([pd.read_csv(file) for file in files], ignore_index=True)

    # Display the number of files and original observations
    print('Number of files:', len(files))
    print('Original observations:', len(df))

    # Remove exact duplicate observations
    print('Exact duplicate rows:', df.duplicated().sum())
    df = df.drop_duplicates().copy()
    print('Remaining observations:', len(df))

    # Convert the peak times into datetime values
    times = pd.to_datetime(df['event_peaktime'], errors='coerce', utc=True)

    # Extract the flare classifications
    classes = df['fl_goescls'].astype('string').str.strip().str.upper()

    # Separate the class letter from the numerical magnitude
    flare_type = classes.str[0]
    magnitude = pd.to_numeric(classes.str[1:], errors='coerce')

    # Convert GOES flare classifications to peak X-ray flux (W/m^2)
    class_flux = {
        'A': 1e-8,
        'B': 1e-7,
        'C': 1e-6,
        'M': 1e-5,
        'X': 1e-4
    }

    flux = flare_type.map(class_flux) * magnitude

    # Store the converted values in the DataFrame
    df['event_peaktime'] = times
    df['flare_type'] = flare_type
    df['flux'] = flux

    # Count missing and zero flux values
    print('Missing or unparseable flux:', flux.isna().sum())
    print('Zero flux:', (flux == 0).sum())

    # Keep only valid observations
    valid = times.notna() & np.isfinite(flux) & (flux > 0)
    df = df.loc[valid].copy()

    # Sort the observations by peak time and reset the index
    df = df.sort_values('event_peaktime')
    df = df.reset_index(drop=True)

    print('Valid observations:', len(df))
    print('C1.0 and above:', (df['flux'] >= 1e-6).sum())

    return df


def main():
    # Import the cleaned DataFrame
    df = load_data()

    # Extract peak times and flux values for plotting
    times = df['event_peaktime']
    flux = df['flux']

    # ------------------------------------------------------------------------------------
    # Figure A: Solar flare intensity throughout 1975-2023
    # ------------------------------------------------------------------------------------

    # Plot creation
    plt.figure(figsize=(12, 5))
    plt.scatter(times, flux, s=2, alpha=0.25, linewidths=0)

    plt.yscale('log')

    plt.xlabel('Time of peak (UTC)')
    plt.ylabel('Nominal peak X-ray flux (W/m²)')
    plt.title('Solar flare peak intensities, 1975–2023')
    plt.grid(True, alpha=0.25)

    plt.tight_layout()
    plt.savefig(folder / 'project_Ia.png', dpi=180)
    plt.close()

    # ------------------------------------------------------------------------------------
    # Figure B: Monthly solar flare occurrences
    # ------------------------------------------------------------------------------------

    # Group observations by month and count valid flux values
    monthly = df.set_index('event_peaktime')['flux'].resample('MS').count()

    # Extract flares classified as C1.0 and above (r = reduced)
    dfr = df[df['flux'] >= 1e-6].copy()

    # Count the reduced observations per month
    monthly_c = dfr.set_index('event_peaktime')['flux'].resample('MS').count()

    # Match the monthly time intervals of both datasets
    # A zero count does not establish continuous observation coverage.
    monthly_c = monthly_c.reindex(monthly.index, fill_value=0)

    # Plot creation
    plt.figure(figsize=(12, 4.5))
    plt.plot(monthly.index, monthly, label='All valid intensities', alpha=0.65, linewidth=0.9)
    plt.plot(monthly_c.index, monthly_c, label='C1.0 and above', linewidth=0.9)

    plt.xlabel('Month (UTC)')
    plt.ylabel('Recorded flares per month')
    plt.title('Monthly solar flare counts')
    plt.legend()
    plt.grid(True, alpha=0.25)

    plt.tight_layout()
    plt.savefig(folder / 'project_Ib.png', dpi=180)
    plt.close()

    # ------------------------------------------------------------------------------------
    # Figure C: Distribution of solar flare intensities
    # ------------------------------------------------------------------------------------

    # Determine the logarithmic range of flux values
    min_flux = np.floor(np.log10(flux.min()))
    max_flux = np.ceil(np.log10(flux.max()))

    # Create 60 logarithmically spaced bins (61 bin edges)
    bins = np.logspace(min_flux, max_flux, 61)

    # Plot creation (counts per logarithmic bin, not a probability density)
    plt.figure(figsize=(9, 5))
    plt.hist(flux, bins=bins, edgecolor='white', linewidth=0.4)

    plt.xscale('log')
    plt.yscale('log')

    # Indicate the boundaries between GOES classifications
    for threshold in [1e-7, 1e-6, 1e-5, 1e-4]:
        plt.axvline(threshold, color='0.4', linestyle='--', linewidth=0.8)

    plt.xlabel('Nominal peak X-ray flux (W/m²)')
    plt.ylabel('Number of flares per logarithmic bin')
    plt.title('Distribution of recorded solar flare intensities')
    plt.grid(True, axis='y', alpha=0.25)

    plt.tight_layout()
    plt.savefig(folder / 'project_Ic.png', dpi=180)
    plt.close()

    # ------------------------------------------------------------------------------------
    # Descriptive Statistics
    # ------------------------------------------------------------------------------------

    # Count the number of flares within each recorded GOES class
    print('Counts by recorded class:')
    print(df['flare_type'].value_counts().reindex(list('ABCMX')))

    # Determine the months with the highest counts
    print('Highest monthly count:', monthly.idxmax(), monthly.max())
    print('Highest monthly C1.0+ count:', monthly_c.idxmax(), monthly_c.max())

    # Determine the number of months with no recorded valid flares
    print('Months with zero valid flares:', (monthly == 0).sum())
    print('Months with zero C1.0+ flares:', (monthly_c == 0).sum())


# Generate the exploratory plots only when this script is run directly
if __name__ == '__main__':
    main()
