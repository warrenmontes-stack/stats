**Statistical Analysis of Solar Flare Intensity and Periodicity (1975–2023)**

# Data

## Source

The data in the `data/` directory were provided in the [solar flare project repository](https://github.com/rweigel/stats/tree/main/project/flares). According to the original project README, the data were downloaded using SunPy from the [Heliophysics Event Knowledgebase (HEK)](https://www.lmsal.com/hek/). The exact origin of the downloaded HEK records [is uncertain](https://community.openastronomy.org/t/what-are-the-sunpy-hek-sources/1213). The original README notes that the first two events in the year 2000 agree with the [NOAA GOES X-ray flare event list](https://www.ngdc.noaa.gov/stp/space-weather/solar-data/solar-features/solar-flares/x-rays/goes/xrs/goes-xrs-report_2000.txt). The supplied 49 annual CSV files contain 99,395 entries from September 1975 through December 2023.

## Interpretation

 The catalog records the start, peak and end times of each event, its GOES X-ray classification, and a NOAA active region identifier. The [GOES X-ray classification](https://hdrl.gsfc.nasa.gov/LWS_Space_Weather/GOES_Xray_descrip.html) describes the peak X-ray irradiance in the 0.1–0.8 nm wavelength band. The classes A, B, C, M and X correspond to nominal flux scales of $10^{-8}$, $10^{-7}$, $10^{-6}$, $10^{-5}$ and $10^{-4}$ W/m², respectively. The numerical magnitude multiplies the class scale; for example, M3.0 corresponds to $3.0\times10^{-5}$ W/m². Peak flux is the maximum rate of received X-ray energy per unit area during a recorded event, not the total energy released by the flare. Converting the full GOES classification to flux retains differences in intensity within each class and permits quantitative comparisons, correlation and Fourier analysis.

Each file was combined into a single DataFrame using `pandas`. Exact duplicate rows were removed and the classifications were converted to nominal peak X-ray flux. Entries with missing, unparseable or zero flux were excluded from intensity analysis. The earliest valid positive-flux observation is November 5, 1975. Records without valid flux are also excluded from the monthly counts in Figure 2. The script [project_I.py](project_I.py) performs this preparation and generates the three exploratory plots.

| Data preparation | Number of observations |
|---|---:|
| Original entries | 99,395 |
| Exact duplicate rows removed | 3,804 |
| Entries remaining | 95,591 |
| Missing or unparseable flux | 3,741 |
| Zero flux | 198 |
| Valid positive flux | 91,652 |
| Valid flux at or above C1.0 | 63,415 |

The observation period begins in September 1975, and the presence of annual files does not guarantee continuous observation. Changes in background X-ray flux, instrument calibration and catalog reporting may affect the detection and classification of flares. The converted flux values are nominal values derived from catalog classifications, not independently recalibrated measurements. These limitations should be considered when comparing periods of solar activity.

A review of the original classifications revealed that nearly all numerical magnitudes before 1980 were whole numbers, compared with about 30% in 1980 and 14% in 1981. This change in reporting precision explains the horizontal bands in the early observations in Figure 1. The cause of the change has not been established. Weak flares may also be undercounted during periods of elevated background X-ray emission ([Wheatland and Litvinenko, 2002](https://scixplorer.org/abs/2002SoPh..211..255W/abstract)). A minimum flux threshold of C1.0 provides an initial selection for subsequent analysis, but does not guarantee completeness.

The original [download script](https://github.com/rweigel/stats/blob/main/project/flares/download.py) specifies December 31 as the ending date of an annual query. Only six calendar years in the supplied data contain flare peaks on December 31. To investigate this, a test query for 1992 was performed with January 1, 1993 as the ending date and results restricted to peak times in 1992.

| 1992 data comparison | Original | Test download |
|---|---:|---:|
| Total entries | 7,629 | 7,644 |
| Entries after duplicate removal | 5,988 | 6,001 |
| Missing classifications after duplicate removal | 1,639 | 1,641 |
| December 31 entries before duplicate removal | 0 | 17 |

The revised query recovered December 31 entries but did not resolve the missing classifications or duplication. The supplied dataset was retained because the suspected omitted days represent a small fraction of the observation period. However, a regularly recurring gap may affect spectral analysis near annual frequencies and their harmonics. The test was limited to 1992; completeness in other years has not been established.

# Exploratory Data Analysis

Figure 1: Peak X-ray flux of recorded solar flares from 1975–2023.

![](project_Ia.png)

The logarithmic vertical axis allows the full range of recorded intensities to be compared. Recurring periods of dense flare activity are visible around 1980–1983, 1989–1992, 2000–2003 and 2012–2015, broadly consistent with the approximately 11-year solar cycle. Horizontal bands before 1980 reflect the lower reporting precision discussed above. The lower boundary of recorded flux also rises during active periods, which may partly reflect the difficulty of detecting weak flares against elevated background emission. This plot does not establish whether individual flares are stronger during active periods or whether more events are recorded, nor does it establish statistically significant periodicity.

Figure 2: Monthly counts of recorded flares with valid intensities, including a separate series restricted to C1.0 and above.

![](project_Ib.png)

Monthly counts vary substantially across the record. The largest monthly count of valid-flux entries is 533 in October 1991. Comparing the two series illustrates how the selection of weaker events affects recorded flare counts. Monthly counts provide a candidate measure of flare activity for later statistical comparisons. A zero count does not establish that no flares physically occurred during that month. These series count valid-intensity entries, not all catalog records.

Figure 3: Distribution of peak X-ray flux using logarithmically spaced bins.

![](project_Ic.png)

Figure 3 combines all valid intensities without regard to event time. The horizontal and vertical axes are logarithmic, and the dashed lines indicate the nominal GOES class boundaries. The 60 logarithmically spaced bins show the number of entries within each multiplicative flux interval, not a normalized probability density per W/m².

| GOES class | Number of valid entries |
|---|---:|
| A | 113 |
| B | 28,124 |
| C | 55,587 |
| M | 7,346 |
| X | 482 |

C-class flares are the most commonly recorded, and higher-intensity events become progressively less common beyond the peak of the distribution. The low counts of very weak flares may reflect detection limitations. This histogram establishes a baseline for comparing normalized intensity distributions during periods of high and low activity. The declining high-flux tail suggests a possible power-law model, but no distribution has yet been fitted or tested.

# Statistical Test

## Description

Does the distribution of solar flare peak X-ray intensities vary with the level of solar activity, and does this variation exhibit statistically significant periodic behavior?

Wheatland (2000) investigated the distribution of waiting times between flares. In contrast, this project focuses on the distribution and temporal variation of individual flare intensities, in addition to recorded occurrence rates.

### Probability of high-intensity flares

The first analysis compares the proportion of high-intensity flares (M1.0 and above) among recorded events at or above C1.0. The year 1975 is excluded from the annual comparison because it is incomplete. For 1976–2023, activity is defined by the annual count of C1.0+ entries. The median annual count is 1,277; the 24 years above this median are classified as high activity and the 24 years below it as low activity. This is a measure of recorded flare activity, not an independent measure of solar activity or observation coverage.

For each group, the estimated proportion for the C1.0 selection is

$$
\hat{p}=\frac{N_M+N_X}{N_C+N_M+N_X}.
$$

The null and alternative hypotheses are

$$
H_0: p_{\mathrm{high}}-p_{\mathrm{low}}=0,
$$

$$
H_a: p_{\mathrm{high}}-p_{\mathrm{low}}\neq0.
$$

Because observations may be correlated in time, uncertainty is estimated using a moving-block bootstrap rather than assuming that individual flares are independent Bernoulli trials. In [project_II.py](project_II.py), contiguous blocks of three years are sampled with replacement to create 20,000 resampled records of 48 years. Annual counts and their original activity labels are kept together. Each resample yields two pooled proportions and their difference. The 2.5th and 97.5th percentiles give approximate 95% confidence intervals. The approximate two-sided P-value is calculated from the centered bootstrap distribution of the difference:

$$
p_{\mathrm{test}}\approx\frac{1+\sum_{b=1}^{B}\mathbf{1}\left(|\Delta\hat p_b^*-\Delta\hat p|\geq|\Delta\hat p|\right)}{B+1},
$$

where $\Delta\hat p=\hat p_{\mathrm{high}}-\hat p_{\mathrm{low}}$, $\Delta\hat p_b^*$ is the difference in resample $b$, $\mathbf{1}$ is an indicator, and $B$ is the number of valid resamples. The significance level is 0.05. Five-year blocks are also used as a sensitivity check. The method assumes the resampled blocks adequately represent temporal variability; it does not eliminate all longer-term dependence or catalog selection bias. Activity labels are held fixed in the resampling.

The analysis is repeated using C5.0 as the minimum flux while keeping the activity groups and M1.0 definition of powerful flares fixed. For either minimum flux $F_{\min}$, the general estimator is

$$
\hat p=\frac{N(F\geq10^{-5}\;\mathrm{W/m^2})}{N(F\geq F_{\min})}.
$$

Here $N$ denotes the number of recorded events satisfying the stated condition. This changes the conditional population and helps reveal sensitivity to the choice of minimum intensity.

### Correlation between activity and intensity

To avoid reducing activity to only two categories, the annual count of C1.0+ flares is used as $x_i$, and the mean base-10 logarithm of the selected peak fluxes is used as $y_i$. For a selected minimum flux, with $m_i$ selected observations in year $i$,

$$
y_i=\frac{1}{m_i}\sum_{j=1}^{m_i}\log_{10}(F_{ij}/F_0),\qquad F_0=1\ \mathrm{W/m^2}.
$$

This is the logarithm of the geometric mean relative to $F_0$. It reduces the influence of exceptionally large fluxes compared with the arithmetic mean. Each of the 48 years receives equal weight. The C1.0+ activity counts remain fixed for the C5.0 intensity analysis. Pearson's sample correlation coefficient (HW6.2) is

$$
r=\frac{S_{xy}}{\sqrt{S_{xx}S_{yy}}},\qquad S_{xy}=\sum_i(x_i-\bar{x})(y_i-\bar{y}),
$$

where $S_{xx}=\sum_i(x_i-\bar{x})^2$ and $S_{yy}=\sum_i(y_i-\bar{y})^2$. The hypotheses are $H_0:\rho=0$ and $H_a:\rho\ne0$. The least-squares line has slope $S_{xy}/S_{xx}$ and intercept $\bar y-(S_{xy}/S_{xx})\bar x$.

Paired annual counts and intensities are resampled together using the same three-year moving-block scheme described above. The central 95% of the bootstrap correlations provides an approximate confidence interval. For the test, the Fisher transformation $z=\frac{1}{2}\ln\left(\frac{1+r}{1-r}\right)$ is used to avoid directly centering a statistic bounded by -1 and 1. The approximate two-sided P-value is

$$
p_{\mathrm{test}}\approx\frac{1+\sum_{b=1}^B\mathbf{1}(|z_b^*-z|\geq |z|)}{B+1}.
$$

Five-year blocks provide a sensitivity check. These tests are approximate, not exact null simulations, and depend on the adequacy of short blocks for representing temporal dependence. Recorded counts and intensity estimates use overlapping observations and are subject to common detection and reporting limitations. Fourier analysis remains to be completed.

## Results

The following results are preliminary and address the relationship between recorded flare activity and intensity. The periodicity portion of the research question has not yet been tested.

### Probability of high-intensity flares

Figure 4: Estimated proportions of M1.0+ flares in low- and high-activity years, with approximate 95% block-bootstrap confidence intervals.

![](project_IIa.png)

| Minimum flux | Low: powerful / total | High: powerful / total | Low proportion | High proportion | High minus low (percentage points) | 95% CI for difference (pp) | Approx. P-value |
|---|---:|---:|---:|---:|---:|---:|---:|
| C1.0 | 906 / 8,086 | 6,920 / 55,304 | 11.20% | 12.51% | +1.31 | [-1.38, 4.70] | 0.3964 |
| C5.0 | 906 / 1,728 | 6,920 / 15,362 | 52.43% | 45.05% | -7.38 | [-9.95, -3.09] | 0.0006 |

With a C1.0 minimum, the observed difference is positive, but the confidence interval includes zero and the null hypothesis is not rejected. With a C5.0 minimum, the observed difference is negative and the approximate test rejects equality at the 0.05 significance level. The five-year block estimates give similar interpretations (P-values 0.4126 and 0.0005, respectively). The C5.0 comparison is an exploratory sensitivity check, not a test of exactly the same conditional probability as C1.0. These results indicate that the relationship between activity and the recorded proportion of intense flares depends on the intensity range selected. Detection bias, changes in reporting and the use of recorded counts to define activity limit physical interpretation. The results do not establish causation or describe the distribution of all physical flares.

### Correlation between activity and intensity

Figure 5: Annual C1.0+ occurrence count versus mean logarithmic flux, with least-squares fits and approximate bootstrap confidence intervals for Pearson's correlation coefficient.

![](project_IIb.png)

| Minimum flux for intensity | Pearson $r$ | 95% CI (3-year blocks) | Approx. P-value | 95% CI (5-year blocks) | Approx. P-value |
|---|---:|---:|---:|---:|---:|
| C1.0 | 0.691 | [0.563, 0.803] | 0.00005 | [0.593, 0.798] | 0.00005 |
| C5.0 | -0.054 | [-0.414, 0.271] | 0.76016 | [-0.412, 0.268] | 0.74936 |

With the C1.0 minimum, a positive association is observed between annual recorded flare counts and typical intensity. The approximate bootstrap test rejects zero correlation at the 0.05 level; no resample reaches the observed threshold, so 0.00005 is the simulation floor, not a precise estimate of the tail probability. With the C5.0 minimum, the association is near zero, the confidence interval includes zero and the null hypothesis is not rejected. These results are consistent with the threshold dependence found in Figure 4, though the statistics measure different quantities. The loss of the positive association at C5.0 does not establish why the association changes: truncation changes the intensity population, and detection bias and catalog coverage may also play a role. The result is an association in recorded events, not evidence that more frequent flaring physically causes stronger flares. Years with few observations have less precise mean intensity estimates; the unweighted annual correlation does not explicitly account for differing precision.

### Preliminary findings

The main finding so far is that the relationship between recorded solar flare activity and peak X-ray intensity depends on the minimum intensity threshold.

| Statistical analysis | C1.0 minimum | C5.0 minimum |
|---|---|---|
| Probability of M1.0+ flares during high activity | 1.31 percentage points higher; not significant | 7.38 percentage points lower; significant |
| Correlation between annual activity and typical intensity | Positive ($r=0.691$); significant | Near zero ($r=-0.054$); not significant |

Significance decisions use $\alpha=0.05$ and the approximate three-year block-bootstrap tests. Five-year blocks give similar conclusions.

Although more intense flares are recorded in high-activity years in absolute numbers, increased flare occurrence does not necessarily imply an increase in the typical intensity or relative frequency of powerful flares. In particular, the positive correlation observed with the C1.0 threshold is not retained with the C5.0 threshold. The proportion analysis also changes direction when the minimum flux is increased.


# References

* [Wheatland, 2000 — The Origin of the Solar Flare Waiting-Time Distribution](https://iopscience.iop.org/article/10.1086/312739)
* [Wheatland and Litvinenko, 2002 — Understanding Solar Flare Waiting-Time Distributions](https://scixplorer.org/abs/2002SoPh..211..255W/abstract)
* [Original data acquisition script](https://github.com/rweigel/stats/blob/main/project/flares/download.py)
* [HEK](https://www.lmsal.com/hek/)
* [NOAA GOES X-ray Flux](https://www.spaceweather.gov/products/goes-x-ray-flux)
* [NASA GOES Satellite Environment Data Description](https://hdrl.gsfc.nasa.gov/LWS_Space_Weather/GOES_Xray_descrip.html)


AI assistance: ChatGPT was used in comparative sections of the CSV Data. As well as the graphing process of the bootstrap CI's .Reviewed manually.
