import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import chi2
from pathlib import Path
from project_I import load_data

folder = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------------------
# DFT : compute the cosine and sine coefficients directly.
# Omit the zero frequency (mean) and the Nyquist term (different normalization).
# ----------------------------------------------------------------------------------------
def periodogram(y, dt):
    N = len(y)
    y = (y - np.mean(y)) / np.std(y, ddof=1)
    t = np.arange(N)
    i = np.arange(1, (N + 1)//2)
    f = i / N
    a = np.zeros(len(f))
    b = np.zeros(len(f))
    for j in range(len(f)):
        a[j] = (2/N) * np.sum(y * np.cos(2*np.pi*f[j]*t))
        b[j] = (2/N) * np.sum(y * np.sin(2*np.pi*f[j]*t))
    I = (N/2) * (a**2 + b**2)
    T = dt / f
    return T, I


# Construct time series. Zero counts are recorded counts, zero intensity is NOT imputed.

def time_series(df, dates, interval, threshold):
    count = np.zeros(len(dates))
    intensity = np.full(len(dates), np.nan)
    proportion = np.full(len(dates), np.nan)
    dfr = df[df['flux'] >= threshold]
    for i in range(len(dates)):
        start = dates[i]
        end = start + interval
        flux = dfr.loc[(dfr['event_peaktime'] >= start) &
                       (dfr['event_peaktime'] < end), 'flux'].to_numpy(dtype=float)
        count[i] = len(flux)
        if count[i] > 0:
            intensity[i] = np.mean(np.log10(flux))
            proportion[i] = np.sum(flux >= 1e-5) / count[i]
    return count, intensity, proportion

# Find the longest consecutive run of defined monthly means at BOTH thresholds.
# Selection depends only on availability.
def complete_run(count):
    start = 0
    best_start = 0
    best_end = 0
    for i in range(len(count)):
        if count[i] == 0:
            start = i + 1
        elif i + 1 - start > best_end - best_start:
            best_start = start
            best_end = i + 1
    return best_start, best_end


def main():
    df = load_data()
    years = pd.date_range('1976-01-01', '2023-01-01', freq='YS', tz='UTC')
    months = pd.date_range('1976-01-01', '2023-12-01', freq='MS', tz='UTC')
    thresholds = [1e-6, 5e-6]
    annual = []
    monthly = []
    for threshold in thresholds:
        annual.append(time_series(df, years, pd.DateOffset(years=1), threshold))
        monthly.append(time_series(df, months, pd.DateOffset(months=1), threshold))
    # C5.0+ is a subset of C1.0+, so a nonzero C5.0+ count guarantees both means exist.
    start, end = complete_run(monthly[1][0])
    print('Monthly zero counts:', np.sum(monthly[0][0] == 0), np.sum(monthly[1][0] == 0))
    print('Complete monthly run:', months[start], 'through', months[end-1], 'N =', end-start)

    # Figure 3a: full annual series (all three quantities, both thresholds).
    # Figure 3b: full monthly counts; Figure 3c: all quantities in complete monthly run.
    # Each spectrum excludes DC and Nyquist. A shared Bonferroni cutoff accounts for
    # all frequencies in all displayed spectra (union bound; no independence required).
    panels = [[], [], []]
    names = ['Recorded count', 'Mean log peak flux', 'M1.0+ proportion']
    for j in range(2):
        for k in range(3):
            panels[0].append(periodogram(annual[j][k], 1.0))
            panels[2].append(periodogram(monthly[j][k][start:end], 1.0))
        panels[1].append(periodogram(monthly[j][0], 1.0))
    tests = 0
    for panel in panels:
        for T, I in panel:
            tests += len(I)
    alpha = 0.05
    cutoff = chi2.ppf(1-alpha/tests, df=2)
    print('Number of spectral bins tested:', tests)
    print('Nominal 5% family-wide cutoff:', cutoff)

    for p in range(3):
        rows = 1 if p == 1 else 3
        fig, axes = plt.subplots(rows, 2, figsize=(11, 3.0*rows + 0.5), squeeze=False)
        for j in range(2):
            for k in range(rows):
                T, I = panels[p][j*rows+k]
                ax = axes[k, j]
                ax.plot(T, I, linewidth=0.9)
                ax.axhline(cutoff, color='tab:red', linestyle='--', linewidth=1,
                           label='Nominal family-wide 5% cutoff')
                ax.set_xscale('log')
                # Label useful periods directly instead of powers of ten.
                ticks = [3, 5, 10, 20, 40] if p == 0 else [3, 6, 12, 24, 60, 120, 240, 480]
                ticks = [value for value in ticks if T.min() <= value <= T.max()]
                ax.set_xticks(ticks)
                ax.set_xticklabels(ticks)
                ax.set_xlim(T.min(), T.max())
                ax.set_xlabel('Period (years)' if p == 0 else 'Period (months)')
                ax.set_ylabel('Standardized power')
                ax.set_title(['C1.0+', 'C5.0+'][j] + ': ' + names[k])
                ax.grid(alpha=0.2)
                ax.legend(fontsize=8, loc='upper left')
                # Print strongest bin and all bins above the nominal threshold.
                imax = np.argmax(I)
                print(f'Figure 3{"abc"[p]}, {['C1.0+', 'C5.0+'][j]}, {names[k]}: strongest T={T[imax]:.4g}, I={I[imax]:.4g}; above cutoff:')
                for l in range(len(T)):
                    if I[l] >= cutoff:
                        P = min(1, tests * chi2.sf(I[l], df=2))
                        print(f'  T={T[l]:.4g}, I={I[l]:.4g}, adjusted nominal P={P:.4g}')
        titles = ['Annual spectra (1976–2023)', 'Monthly count spectra (1976–2023)',
                  f'Monthly spectra ({months[start]:%b %Y}–{months[end-1]:%b %Y})']
        fig.suptitle(titles[p])
        fig.tight_layout()
        plt.savefig(folder / ('project_III' + 'abc'[p] + '.png'), dpi=180)
        plt.close()

if __name__ == '__main__':
    main()
