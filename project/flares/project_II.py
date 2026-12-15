import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm, t
from pathlib import Path
from project_I import load_data

folder = Path(__file__).resolve().parent


# Data preparation: one observation per calendar year


df = load_data()
df['year'] = df['event_peaktime'].dt.year

# 1975 is a partial year. Use 1976-2023 for annual comparisons.
years = np.arange(1976, 2024)
x = np.zeros(len(years))

# Recorded activity is the annual count of C1.0+ flares.
# Use the same x values for both minimum intensity thresholds.
for i in range(len(years)):
    dfr = df[df['year'] == years[i]]
    x[i] = np.sum(dfr['flux'] >= 1e-6)

# Regression (HW5.1) and correlation hypothesis test (HW6.2)


def compute(x, y):
    n = len(x)
    Sxx = np.sum((x - np.mean(x))**2)
    Syy = np.sum((y - np.mean(y))**2)
    Sxy = np.sum((x - np.mean(x)) * (y - np.mean(y)))

    b1 = Sxy / Sxx
    b0 = np.mean(y) - b1 * np.mean(x)
    r = Sxy / np.sqrt(Sxx * Syy)

    # Fisher transformation and two-sided test of rho = 0
    v = 0.5 * np.log((1 + r) / (1 - r))
    z = v * np.sqrt(n - 3)
    P = 2 * norm.cdf(-abs(z))

    print('n =', n)
    print('Sxx, Syy, Sxy =', Sxx, Syy, Sxy)
    print('b0, b1 =', b0, b1)
    print('r, v, z, P =', r, v, z, P)
    return b0, b1, r, P


# Figure 2a: Annual proportion of M1.0+ flares (HW9.1)


plt.figure(figsize=(11, 5))

for j in range(2):
    threshold = [1e-6, 5e-6][j]
    n = np.zeros(len(years))
    k = np.zeros(len(years))

    for i in range(len(years)):
        dfr = df[df['year'] == years[i]]
        dfr = dfr[dfr['flux'] >= threshold]
        n[i] = len(dfr)
        k[i] = np.sum(dfr['flux'] >= 1e-5)

    # A year without selected events has no defined proportion.
    valid = n > 0
    p = k[valid] / n[valid]
    m = n[valid]
    xx = x[valid]

    # Score confidence interval (HW9.1), 95% confidence level
    z = norm.ppf(0.975)
    center = (p + z**2 / (2*m)) / (1 + z**2/m)
    half = z * np.sqrt(p*(1-p)/m + z**2/(4*m**2)) / (1 + z**2/m)
    lower = center - half
    upper = center + half

    print('\nFigure 2a: minimum flux =', threshold)
    print('Selected counts: min, max =', m.min(), m.max())
    b0, b1, r, P = compute(xx, 100*p)

    plt.subplot(1, 2, j+1)
    # Asymmetric error bars: distance from the estimate to each CI endpoint
    # np.maximum removes tiny negative roundoff at p = 0 or 1.
    plt.errorbar(xx, 100*p, yerr=[100*np.maximum(p-lower, 0), 100*np.maximum(upper-p, 0)],
                 fmt='o', markersize=4, capsize=2, alpha=0.65,
                 label='95% score CI')
    fit_x = np.array([xx.min(), xx.max()])
    plt.plot(fit_x, b0 + b1*fit_x, label='Least-squares fit')
    plt.xlabel('Annual C1.0+ flare count')
    plt.ylabel('M1.0+ among selected flares (%)')
    plt.title(['Minimum C1.0', 'Minimum C5.0'][j] + f'\nr = {r:.3f}, P = {P:.3g}')
    plt.legend(fontsize=9)
    plt.grid(alpha=0.25)

plt.tight_layout()
plt.savefig(folder / 'project_IIa.png', dpi=180)
plt.close()


# Figure 2b: Annual mean log peak flux 


plt.figure(figsize=(11, 5))

for j in range(2):
    threshold = [1e-6, 5e-6][j]
    y = np.full(len(years), np.nan)
    error = np.full(len(years), np.nan)

    for i in range(len(years)):
        dfr = df[df['year'] == years[i]]
        dfr = dfr[dfr['flux'] >= threshold]
        flux = dfr['flux'].to_numpy(dtype=float)
        n = len(flux)

        # Flux values are in W/m^2; use log10 of their numerical values.
        if n > 0:
            log_flux = np.log10(flux)
            y[i] = np.mean(log_flux)
        if n > 1:
            s = np.std(log_flux, ddof=1)
            error[i] = t.ppf(0.975, n-1) * s / np.sqrt(n)

    # A missing intensity is not zero. Keep only defined annual means.
    valid = np.isfinite(y)
    xx = x[valid]
    yy = y[valid]

    print('\nFigure 2b: minimum flux =', threshold)
    b0, b1, r, P = compute(xx, yy)

    plt.subplot(1, 2, j+1)
    plt.errorbar(xx, yy, yerr=error[valid], fmt='o', markersize=4,
                 capsize=2, alpha=0.65, label='95% t CI')
    fit_x = np.array([xx.min(), xx.max()])
    plt.plot(fit_x, b0 + b1*fit_x, label='Least-squares fit')
    plt.xlabel('Annual C1.0+ flare count')
    plt.ylabel(r'Mean $\log_{10}(F/F_0)$')
    plt.title(['Minimum C1.0', 'Minimum C5.0'][j] + f'\nr = {r:.3f}, P = {P:.3g}')
    plt.legend(fontsize=9)
    plt.grid(alpha=0.25)

plt.tight_layout()
plt.savefig(folder / 'project_IIb.png', dpi=180)
plt.close()
#AI assistance used in the graphing section of this file.