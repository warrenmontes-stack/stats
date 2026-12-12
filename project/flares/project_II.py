import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from project_I import load_data

folder = Path(__file__).resolve().parent


# Part II: Probability of high-intensity flares


# Import the cleaned dataset and exclude the partial year of 1975
df = load_data()
df['year'] = df['event_peaktime'].dt.year
df = df[df['year'].between(1976, 2023)].copy()
years = np.arange(1976, 2024)

# Count C1.0+ flares per year to define recorded activity
# Keep this activity definition fixed for both intensity thresholds.
dfr = df[df['flux'] >= 1e-6]
activity = dfr.groupby('year').size().reindex(years, fill_value=0)
cutoff = activity.median()
high = activity.to_numpy() > cutoff
low = ~high

print('\nMedian annual count:', cutoff)
print('Low and high activity years:', low.sum(), high.sum())


# Confidence intervals and hypothesis test


# Estimate the two pooled proportions from selected annual counts.
# Each flare has equal weight in its activity group.
def proportions(n, k, group):
    nh = np.sum(n * group, axis=-1)
    nl = np.sum(n * ~group, axis=-1)
    kh = np.sum(k * group, axis=-1)
    kl = np.sum(k * ~group, axis=-1)
    with np.errstate(divide='ignore', invalid='ignore'):
        ph = kh / nh
        pl = kl / nl
    return pl, ph


# Resample contiguous blocks of years, keeping counts and activity labels together.
# The centered bootstrap distribution approximates the null distribution.
def block_bootstrap(n, k, group, block_length=3, B=20000):
    rng = np.random.default_rng(42)
    N = len(n)
    blocks = int(np.ceil(N / block_length))
    starts = rng.integers(0, N - block_length + 1, size=(B, blocks))
    indices = starts[:, :, None] + np.arange(block_length)
    indices = indices.reshape(B, -1)[:, :N]

    pl, ph = proportions(n, k, group)
    pl_b, ph_b = proportions(n[indices], k[indices], group[indices])
    valid = np.isfinite(pl_b) & np.isfinite(ph_b)
    pl_b, ph_b = pl_b[valid], ph_b[valid]

    difference = ph - pl
    diff_b = ph_b - pl_b
    ci = np.percentile([pl_b, ph_b], [2.5, 97.5], axis=1)
    diff_ci = np.percentile(diff_b, [2.5, 97.5])
    null = diff_b - difference
    p_value = (1 + np.sum(np.abs(null) >= abs(difference))) / (len(null) + 1)
    return np.array([pl, ph]), ci, difference, diff_ci, p_value


# Use two minimum intensity thresholds to assess sensitivity to weak-flare selection.
# The definition of a powerful flare (M1.0+) stays unchanged.
results = []
for threshold in [1e-6, 5e-6]:
    sample = df[df['flux'] >= threshold].copy()
    sample['powerful'] = sample['flux'] >= 1e-5
    annual = sample.groupby('year')['powerful'].agg(['size', 'sum'])
    annual = annual.reindex(years, fill_value=0)
    n = annual['size'].to_numpy()
    k = annual['sum'].to_numpy()

    print('\nMinimum flux:', threshold)
    print('Low group (total, powerful):', n[low].sum(), k[low].sum())
    print('High group (total, powerful):', n[high].sum(), k[high].sum())
    for L in [3, 5]:
        p, ci, difference, diff_ci, p_value = block_bootstrap(n, k, high, L)
        print(f'{L}-year blocks: proportions = {100*p}, CI (%) = {100*ci}')
        print(f'Difference = {100*difference:.4f} percentage points')
        print(f'Difference CI (percentage points) = {100*diff_ci}')
        print(f'Approximate two-sided p-value = {p_value:.4f}')
        if L == 3:
            results.append((p, ci))


# Figure D: Probability of M1.0+ flares with 95% confidence intervals


fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
for i, (p, ci) in enumerate(results):
    # Convert proportions to percentages and calculate asymmetric error bars
    errors = np.array([p - ci[0], ci[1] - p])
    ax = axes[i]
    ax.errorbar([0, 1], 100*p, yerr=100*errors, fmt='o', capsize=5)
    ax.set_xticks([0, 1], ['Low activity', 'High activity'])
    ax.set_xlim(-0.4, 1.4)
    ax.set_ylim(bottom=0)
    ax.set_title(['Minimum C1.0', 'Minimum C5.0'][i])
    ax.set_ylabel('M1.0+ flares (% of selected flares)')
    ax.grid(True, axis='y', alpha=0.25)
    for j in range(2):
        ax.annotate(f'{100*p[j]:.2f}%', (j, 100*p[j]),
                    xytext=(10, 0), textcoords='offset points', va='center')
fig.suptitle('Probability of high-intensity flares by recorded activity')
fig.text(0.5, 0.02, 'Error bars: 95% moving-block bootstrap confidence intervals (3-year blocks)', ha='center', fontsize=10)
plt.tight_layout(rect=(0, 0.06, 1, 0.94))
plt.savefig(folder / 'project_IIa.png', dpi=180)
plt.close()


# Correlation between annual recorded activity and typical flare intensity

# Pearson correlation coefficient (HW6.2). The last axis contains years.
def correlation(x, y):
    dx = x - np.mean(x, axis=-1, keepdims=True)
    dy = y - np.mean(y, axis=-1, keepdims=True)
    Sxx = np.sum(dx**2, axis=-1)
    Syy = np.sum(dy**2, axis=-1)
    Sxy = np.sum(dx * dy, axis=-1)
    with np.errstate(divide='ignore', invalid='ignore'):
        r = Sxy / np.sqrt(Sxx * Syy)
    return r


# Resample paired annual activity and intensity in consecutive blocks.
def correlation_bootstrap(x, y, block_length=3, B=20000):
    rng = np.random.default_rng(42)
    N = len(x)
    blocks = int(np.ceil(N / block_length))
    starts = rng.integers(0, N - block_length + 1, size=(B, blocks))
    indices = starts[:, :, None] + np.arange(block_length)
    indices = indices.reshape(B, -1)[:, :N]

    r = correlation(x, y)
    r_b = correlation(x[indices], y[indices])
    r_b = r_b[np.isfinite(r_b)]
    ci = np.percentile(r_b, [2.5, 97.5])
    # Center the Fisher-transformed correlations (HW6.2) at zero.
    z = np.arctanh(r)
    z_b = np.arctanh(np.clip(r_b, -1 + 1e-12, 1 - 1e-12))
    null = z_b - z
    p_value = (1 + np.sum(np.abs(null) >= abs(z))) / (len(null) + 1)
    return r, ci, p_value


# Use the same C1.0+ activity counts for both intensity selections.
x = activity.to_numpy(dtype=float)

# Figure E: Annual flare activity versus mean logarithmic intensity
fig, axes = plt.subplots(1, 2, figsize=(11, 5.1), sharex=True)
for i, threshold in enumerate([1e-6, 5e-6]):
    sample = df[df['flux'] >= threshold].copy()
    sample['log_flux'] = np.log10(sample['flux'])  # flux expressed in W/m^2
    annual_mean = sample.groupby('year')['log_flux'].mean().reindex(years)
    y = annual_mean.to_numpy(dtype=float)

    # Missing intensities must not be treated as zero or compressed in time.
    if not np.all(np.isfinite(y)):
        raise ValueError('Annual intensity undefined for one or more years.')

    Sxx = np.sum((x - x.mean())**2)
    Syy = np.sum((y - y.mean())**2)
    Sxy = np.sum((x - x.mean()) * (y - y.mean()))
    slope = Sxy / Sxx
    intercept = y.mean() - slope * x.mean()

    print('\nCorrelation: minimum flux =', threshold)
    print('Years:', len(x))
    print('Sxx, Syy, Sxy:', Sxx, Syy, Sxy)
    for L in [3, 5]:
        r, ci, p_value = correlation_bootstrap(x, y, L)
        print(f'{L}-year blocks: r = {r:.5f}, 95% CI = {ci}, p = {p_value:.5f}')
        if L == 3:
            r_plot, ci_plot, p_plot = r, ci, p_value

    ax = axes[i]
    ax.scatter(x, y, s=24, alpha=0.75, label='One year')
    xx = np.array([x.min(), x.max()])
    ax.plot(xx, intercept + slope * xx, label='Least-squares fit')
    ax.set_title(['Minimum C1.0', 'Minimum C5.0'][i])
    ax.set_xlabel('Annual C1.0+ flare count')
    ax.set_ylabel(r'Mean $\log_{10}(F/[1\,\mathrm{W/m^2}])$')
    ax.grid(True, alpha=0.25)
    ax.legend(loc='lower right', fontsize=9)
    ax.text(0.03, 0.97,
            f'r = {r_plot:.3f}\n95% CI: [{ci_plot[0]:.3f}, {ci_plot[1]:.3f}]\nApprox. P = {p_plot:.5f}',
            transform=ax.transAxes, va='top', fontsize=9,
            bbox=dict(facecolor='white', edgecolor='0.8', alpha=0.9))
fig.suptitle('Annual flare occurrence and typical peak intensity, 1976–2023')
fig.text(0.5, 0.02, 'Uncertainty: paired moving-block bootstrap (3-year blocks); 48 annual observations', ha='center', fontsize=9)
plt.tight_layout(rect=(0, 0.055, 1, 0.94))
plt.savefig(folder / 'project_IIb.png', dpi=180)
plt.close()

#AI Assistance Used for the creation of bootstrap confidence interval plots.