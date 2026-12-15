**Statistical Analysis of Solar Flare Intensity and Periodicity (1975–2023)**


# Data

## Source

The data in the `data/` directory were provided in the [solar flare project repository](https://github.com/rweigel/stats/tree/main/project/flares). According to the original project README, the data were downloaded using SunPy from the [Heliophysics Event Knowledgebase (HEK)](https://www.lmsal.com/hek/). The exact provenance of the downloaded HEK records [is uncertain](https://community.openastronomy.org/t/what-are-the-sunpy-hek-sources/1213). The original README notes that the first two events in the year 2000 agree with the [NOAA GOES X-ray flare event list](https://www.ngdc.noaa.gov/stp/space-weather/solar-data/solar-features/solar-flares/x-rays/goes/xrs/goes-xrs-report_2000.txt). The supplied 49 annual CSV files contain 99,395 entries from September 1975 through December 2023.

## Interpretation

Solar flares are sudden releases of energy from the Sun. The catalog records the start, peak and end times of each event, its GOES X-ray classification, and a NOAA active region identifier. The [GOES X-ray classification](https://hdrl.gsfc.nasa.gov/LWS_Space_Weather/GOES_Xray_descrip.html) describes the peak X-ray irradiance in the 0.1–0.8 nm wavelength band. The classes A, B, C, M and X correspond to nominal flux scales of $10^{-8}$, $10^{-7}$, $10^{-6}$, $10^{-5}$ and $10^{-4}$ W/m², respectively. The numerical magnitude multiplies the class scale; for example, M3.0 corresponds to $3.0\times10^{-5}$ W/m². Peak flux is the maximum rate of received X-ray energy per unit area during a recorded event, not the total energy released by the flare. Converting the full GOES classification to flux retains differences in intensity within each class and permits quantitative comparisons, correlation and Fourier analysis.

### Data preparation

Each file was combined into a single DataFrame using `pandas`. Exact duplicate rows were removed and the classifications were converted to nominal peak X-ray flux. Entries with missing, unparseable or zero flux were excluded from intensity analysis. The earliest valid positive-flux observation is November 5, 1975. Records without valid flux are also excluded from the monthly counts in Figure 1b. The script [project_I.py](project_I.py) performs this preparation and generates the three exploratory plots.

| Data preparation | Number of observations |
|---|---:|
| Original entries | 99,395 |
| Exact duplicate rows removed | 3,804 |
| Entries remaining | 95,591 |
| Missing or unparseable flux | 3,741 |
| Zero flux | 198 |
| Valid positive flux | 91,652 |
| Valid flux at or above C1.0 | 63,415 |

### Data limitations

The observation period begins in September 1975, and the presence of annual files does not guarantee continuous observation. Changes in background X-ray flux, instrument calibration and catalog reporting may affect the detection and classification of flares. The converted flux values are nominal values derived from catalog classifications, not independently recalibrated measurements. These limitations should be considered when comparing periods of solar activity.

A review of the original classifications revealed that nearly all numerical magnitudes before 1980 were whole numbers, compared with about 30% in 1980 and 14% in 1981. This change in reporting precision explains the horizontal bands in the early observations in Figure 1a. The cause of the change has not been established. Weak flares may also be undercounted during periods of elevated background X-ray emission ([Wheatland and Litvinenko, 2002](https://scixplorer.org/abs/2002SoPh..211..255W/abstract)). A minimum flux threshold of C1.0 provides an initial selection for subsequent analysis, but does not guarantee completeness.

### Data acquisition check

The original [download script](https://github.com/rweigel/stats/blob/main/project/flares/download.py) specifies December 31 as the ending date of an annual query. Only six calendar years in the supplied data contain flare peaks on December 31. To investigate this, a test query for 1992 was performed with January 1, 1993 as the ending date and results restricted to peak times in 1992.

| 1992 data comparison | Original | Test download |
|---|---:|---:|
| Total entries | 7,629 | 7,644 |
| Entries after duplicate removal | 5,988 | 6,001 |
| Missing classifications after duplicate removal | 1,639 | 1,641 |
| December 31 entries before duplicate removal | 0 | 17 |

The revised query recovered December 31 entries but did not resolve the missing classifications or duplication. The supplied dataset was retained because the suspected omitted days represent a small fraction of the observation period. However, a regularly recurring gap may affect spectral analysis near annual frequencies and their harmonics. The test was limited to 1992; completeness in other years has not been established.

# Exploratory Data Analysis

Figure 1a: Peak X-ray flux of recorded solar flares from 1975–2023.

![](project_Ia.png)

The logarithmic vertical axis allows the full range of recorded intensities to be compared. Recurring periods of dense flare activity are visible around 1980–1983, 1989–1992, 2000–2003 and 2012–2015, broadly consistent with the approximately 11-year solar cycle. Horizontal bands before 1980 reflect the lower reporting precision discussed above. The lower boundary of recorded flux also rises during active periods, which may partly reflect the difficulty of detecting weak flares against elevated background emission. This plot does not establish whether individual flares are stronger during active periods or whether more events are recorded, nor does it establish statistically significant periodicity.

Figure 1b: Monthly counts of recorded flares with valid intensities, including a separate series restricted to C1.0 and above.

![](project_Ib.png)

Monthly counts vary substantially across the record. The largest monthly count of valid-flux entries is 533 in October 1991. Comparing the two series illustrates how the selection of weaker events affects recorded flare counts. Monthly counts provide a candidate measure of flare activity for later statistical comparisons. A zero count does not establish that no flares physically occurred during that month. These series count valid-intensity entries, not all catalog records.

Figure 1c: Distribution of peak X-ray flux using logarithmically spaced bins.

![](project_Ic.png)

Figure 1c combines all valid intensities without regard to event time. The horizontal and vertical axes are logarithmic, and the dashed lines indicate the nominal GOES class boundaries. The 60 logarithmically spaced bins show the number of entries within each multiplicative flux interval, not a normalized probability density per W/m².

| GOES class | Number of valid entries |
|---|---:|
| A | 113 |
| B | 28,124 |
| C | 55,587 |
| M | 7,346 |
| X | 482 |

C-class flares are the most commonly recorded, and higher-intensity events become progressively less common beyond the peak of the distribution. The low counts of very weak flares may reflect detection limitations. This histogram establishes a baseline for investigating intensity differences across activity levels. The declining high-flux tail suggests a possible power-law model, but no distribution has been fitted or tested.

# Statistical Test

## Description

### Research question

Does the distribution of solar flare peak X-ray intensities vary with the level of solar activity, and does this variation exhibit statistically significant periodic behavior?

[Wheatland (2000)](https://iopscience.iop.org/article/10.1086/312739) studied the waiting-time distribution of solar flares. This project instead examines how two characteristics of the recorded intensity distribution (the proportion of powerful flares and the mean logarithmic flux) relate to occurrence counts, and compares their periodic behavior.

### Part II: Recorded flare activity and intensity

Let $x_i$ be the number of recorded flares with flux at or above C1.0 in calendar year $i$. The annual comparison uses 1976–2023 (48 years); the partial year 1975 remains in the exploratory figures. Activity is represented by the actual annual count, without dividing years into high and low groups. Counts are a proxy for recorded solar flare activity, not an independent measurement of overall solar activity.

Two response variables are examined. For each minimum flux $F_{\min}$ (C1.0 or C5.0), let $m_i$ be the number of selected events in year $i$ and $k_i$ the number of those events at or above M1.0. The annual proportion of powerful flares is

$$
\hat p_i=\frac{k_i}{m_i}.
$$

This is a relative frequency (HW1.1). The second response is the annual mean logarithmic flux. We begin with the ordinary sample mean:

$$
\bar x=\frac{1}{n}\sum_{j=1}^{n}x_j.
$$

For year $i$, let $F_{ij}$ be the peak X-ray flux of selected flare $j$, and let $m_i$ be the sample size. The arithmetic mean of the original flux measurements would be

$$
\bar F_i=\frac{1}{m_i}\sum_{j=1}^{m_i}F_{ij}.
$$

Because flare fluxes span several orders of magnitude, we first transform each measurement to a dimensionless logarithmic value:

$$
L_{ij}=\log_{10}\left(\frac{F_{ij}}{F_0}\right),\qquad F_0=1\ \mathrm{W/m^2}.
$$

Applying the same sample mean formula to these transformed observations gives

$$
y_i=\frac{1}{m_i}\sum_{j=1}^{m_i}L_{ij}=\frac{1}{m_i}\sum_{j=1}^{m_i}\log_{10}\left(\frac{F_{ij}}{F_0}\right).
$$

Taking logarithms before averaging reduces the influence of exceptionally large fluxes and retains the numerical intensity information of every selected flare. This is the mean of the logarithms, not the logarithm of the arithmetic mean. Both response variables are calculated at each threshold, using the same C1.0+ activity counts for comparison. A year with no selected flares would have an undefined proportion and mean, not zero; all 48 years have selected events at both thresholds. Each year has equal weight in the regression and correlation. The C5.0 analysis is a sensitivity check motivated by the weak-flare detection limitations, not a replacement for the C1.0 analysis.

### Confidence intervals and error bars (HW4.1 and HW9.1)

The 95% score interval for an annual proportion is $c_i\pm h_i$, where

$$
c_i=\frac{\hat p_i+z_c^2/(2m_i)}{1+z_c^2/m_i}
$$

and

$$
h_i=\frac{z_c\sqrt{\hat p_i(1-\hat p_i)/m_i+z_c^2/(4m_i^2)}}{1+z_c^2/m_i},\qquad z_c=1.96.
$$

The score interval is used because some annual samples are small or have proportions of zero or one. The plotted lower and upper error lengths are $\hat p_i-(c_i-h_i)$ and $(c_i+h_i)-\hat p_i$, respectively. Figure 2a expresses these values as percentages.

For mean logarithmic intensity, HW4.1 gives the Student's t interval (Devore, Eq. 7.15):

$$
y_i\pm t_{\alpha/2,m_i-1}\frac{s_i}{\sqrt{m_i}},
$$

where $s_i$ is the sample standard deviation of the logarithmic fluxes in year $i$, and $\alpha=0.05$. An interval is not calculated when $m_i=1$. The annual mean itself is retained in the regression.

These are model-based intervals for the underlying annual proportion or mean, not estimates of instrument measurement error. The score interval assumes independent Bernoulli observations; the t interval assumes independent observations and a normal population (or an adequate large-sample approximation). Flare clustering and small samples may make the intervals unreliable or too narrow.

### Regression and hypothesis testing (HW5.1 and HW6.2)

For either response, denote the annual observations by $(x_i,y_i)$, with $n=48$. In Figure 2a the response is $y_i=100\hat p_i$; in Figure 2b it is the mean logarithmic flux defined above. Using the notation in HW5.1 and HW6.2,

$$
S_{xx}=\sum_{i=1}^n(x_i-\bar x)^2,\qquad S_{yy}=\sum_{i=1}^n(y_i-\bar y)^2
$$

$$
S_{xy}=\sum_{i=1}^n(x_i-\bar x)(y_i-\bar y).
$$

The least-squares fit is $\hat y=b_0+b_1x$, where

$$
b_1=\frac{S_{xy}}{S_{xx}},\qquad b_0=\bar y-b_1\bar x.
$$

Pearson's sample correlation coefficient is

$$
r=\frac{S_{xy}}{\sqrt{S_{xx}S_{yy}}}.
$$

The two-sided hypothesis test is

$$
H_0:\rho=0,\qquad H_a:\rho\ne0.
$$

Here $\rho$ is the population correlation. Following HW6.2 (Devore, Example 12.18), the Fisher transformation and the standardized test statistic for zero population correlation are

$$
v=\frac{1}{2}\ln\left(\frac{1+r}{1-r}\right),\qquad z=v\sqrt{n-3}.
$$

The two-sided P-value is $P=2\Phi(-|z|)$, where $\Phi$ is the standard normal cumulative distribution function. At the chosen significance level $\alpha=0.05$, the null hypothesis is rejected if $P<0.05$ under the model assumptions. This approximate test assumes independent pairs from an appropriate bivariate normal population. Consecutive years may be correlated, annual proportions are bounded, and precision varies by year. Thus the reported P-values and significance decisions are nominal, not adjusted for temporal dependence or unequal precision. The fitted lines are descriptive unweighted regressions. No causal claim is made.

The calculations and plots are produced by [project_II.py](project_II.py). The formulas above are based on the [course assignments](https://rweigel.github.io/stats/hw.html) and Devore (2012).

### Part III: Discrete Fourier transform and periodogram (HW5.2, HW6.1 and HW8.1)

Fourier analysis tests for recurring variations rather than a relationship between two variables. Three regularly sampled sequences are investigated: the number of recorded flares, the mean logarithmic flux and the proportion at or above M1.0. All three are calculated separately at C1.0 and C5.0. Unlike Part II, the count series in Part III uses its own minimum threshold, so we can compare occurrence at both thresholds. Annual sequences use 48 calendar years (1976–2023). Monthly count sequences use all 576 months in those years. Months with no selected events have a recorded count of zero, but undefined mean intensity and proportion. There are 56 such months at C1.0 and 130 at C5.0. To avoid interpolating or deleting time steps, the monthly intensity comparison uses the longest consecutive run with at least one selected event at both thresholds: August 1997–September 2005 (98 months). The same run is used for counts, mean intensity and proportion. This selection is based on availability, not the periodogram results, and may preferentially represent active years.

Each series is standardized to remove differences in units and overall variation:

$$
u_t=\frac{y_t-\bar y}{s},\qquad t=0,1,\ldots,N-1.
$$

Here $s$ is the sample standard deviation of the series. Using the DFT convention from HW5.2,

$$
f_i=\frac{i}{N},\qquad a_i=\frac{2}{N}\sum_{t=0}^{N-1}u_t\cos(2\pi f_it),\qquad b_i=\frac{2}{N}\sum_{t=0}^{N-1}u_t\sin(2\pi f_it).
$$

The periodogram amplitude from HW8.1 and corresponding physical period are

$$
I(f_i)=\frac{N}{2}(a_i^2+b_i^2),\qquad T_i=\frac{\Delta t}{f_i}.
$$

The sampling interval $\Delta t$ is one year or one month, so $T_i$ has the corresponding units. The zero frequency (mean) and the Nyquist frequency for even $N$ are omitted because the latter has a different coefficient normalization and null distribution. Monthly calendar bins are treated as equal time steps; their durations in days differ slightly.

For each tested frequency, $H_0$ is that the series is independent Gaussian noise with no periodic component at that frequency, and $H_a$ is that the observed spectral power is greater than expected under that noise model. In HW8.1, for independent standard normal noise with known variance, $I(f_i)$ follows a chi-squared distribution with two degrees of freedom. Here standardization uses the estimated sample variance, so the chi-squared comparison is approximate. The upper-tail probability is $P_i=P(\chi^2_2\ge I(f_i))$.

Because we search many frequencies rather than specifying one beforehand, we use a conservative multiple-comparison cutoff. Across the 14 displayed spectra there are $m=1000$ frequency bins (including repeated tests across related spectra). Dividing the desired overall significance level by $m$ gives $0.05/1000=0.00005$. This adjustment, commonly called the Bonferroni correction, follows from the probability addition bound: the chance of at least one false rejection is no greater than the sum of the individual false rejection probabilities when those probabilities are valid. No independence between frequency tests is required for this bound. The nominal cutoff obtained from the chi-squared distribution is

$$
I_c=\chi^2_{2,\,1-0.05/1000}=19.807.
$$

The dashed lines in Figures 3a–3c indicate this cutoff. This is a deliberately conservative extension of the single-frequency test in HW8.1, not a new noise model. Solar activity is temporally correlated, counts are discrete, annual and monthly intensity estimates have unequal precision, and the catalog contains potential gaps. Thus the cutoff and significance statements are comparisons to an approximate white-noise reference, not calibrated evidence against all nonperiodic solar models. A high periodogram value is not proof of a physical cycle, and a low value does not establish the absence of periodicity. The calculations are in [project_III.py](project_III.py).

## Results

### Part II: Annual proportion of powerful flares

Figure 2a: Annual percentage of selected flares at or above M1.0 versus annual C1.0+ count. Error bars are 95% score intervals for individual annual proportions.

![](project_IIa.png)

| Minimum flux | Years | Slope (percentage points per 1,000 flares) | $r$ | $z$ | Nominal P-value |
|---|---:|---:|---:|---:|---:|
| C1.0 | 48 | 1.768 | 0.405 | 2.882 | 0.00395 |
| C5.0 | 48 | -0.426 | -0.032 | -0.212 | 0.832 |

At C1.0, the annual proportion tends to increase with recorded activity. The nominal test rejects zero correlation. At C5.0, the correlation is close to zero and the nominal test fails to reject zero correlation. The selected counts per year range from 9 to 4,013 at C1.0 and from 1 to 1,683 at C5.0; the wider intervals in some years reflect the smaller samples. The fitted lines do not use the error bars as weights. Increasing the threshold changes the conditional population, so the two proportions should not be interpreted as estimates of the same probability.

### Part II: Annual mean logarithmic intensity

Figure 2b: Annual mean logarithmic peak flux versus annual C1.0+ count. Error bars are 95% t intervals for individual annual means where defined.

![](project_IIb.png)

| Minimum flux | Years | Slope (log flux per 1,000 flares) | $r$ | $z$ | Nominal P-value |
|---|---:|---:|---:|---:|---:|
| C1.0 | 48 | 0.06498 | 0.691 | 5.701 | $1.19\times10^{-8}$ |
| C5.0 | 48 | -0.00392 | -0.054 | -0.362 | 0.717 |

A positive linear association appears for C1.0, but it is nearly absent for C5.0. The nominal correlation test rejects zero correlation only at C1.0. A single-observation year in the C5.0 sample has a plotted mean but no t interval. No annual means are imputed.

### Interpretation of Part II

Both analyses show that the association between recorded occurrence and intensity is sensitive to the selected minimum flux. The positive associations observed at C1.0 do not persist at C5.0. This is consistent with the possibility that the detection of weaker flares changes with solar activity, but it does not establish the cause of the association. The activity count and response use overlapping catalog entries, and observational coverage, reporting precision, changing detection sensitivity and temporal dependence all limit interpretation. The P-values and error bars rely on the classroom model assumptions and should be interpreted cautiously. These comparisons address the relative frequency of powerful flares and the mean log intensity, not equality of the entire intensity distribution.

### Part III: Periodicity of occurrence and intensity

Figure 3a: Periodograms of annual recorded counts, mean logarithmic flux and proportion of M1.0+ events, 1976–2023. The two columns use different minimum fluxes.

![](project_IIIa.png)

| Annual series | C1.0+: strongest period (years) | Power | C5.0+: strongest period (years) | Power |
|---|---:|---:|---:|---:|
| Recorded count | 9.6 | 13.41 | 12 | 11.47 |
| Mean log flux | 12 | 16.80 | 9.6 | 7.39 |
| M1.0+ proportion | 12 | 13.30 | 9.6 | 6.11 |

All six strongest annual bins lie near the approximately 11-year solar cycle, but none exceeds the conservative nominal cutoff of 19.807. The 48-year record gives a frequency spacing of $1/48$ cycles/year; periods of 9.6 and 12 years are neighboring DFT bins, not evidence for distinct physical cycles. The standardized intensity and proportion peaks are smaller at C5.0 than at C1.0.

Figure 3b: Periodograms of monthly occurrence counts over the full 48-year interval.

![](project_IIIb.png)

| Minimum flux | Strongest period (months) | Equivalent years | Power | Adjusted nominal P-value |
|---|---:|---:|---:|---:|
| C1.0 | 115.2 | 9.6 | 131.0 | $3.66\times10^{-26}$ |
| C5.0 | 144 | 12 | 88.69 | $5.52\times10^{-17}$ |

For both thresholds, the 96-, 115.2-, 144- and 576-month bins exceed the nominal cutoff. The first three describe broad power in the solar-cycle range (8–12 years), not necessarily three separate cycles. The 576-month bin spans the entire observation interval and may reflect long-term variation or a trend rather than a recurring cycle. No shorter period passes the cutoff. The annual and monthly spectra use overlapping data, so their results are not independent confirmations. The very small nominal probabilities reflect departure from the white-noise reference, rather than precise evidence for a particular physical period. Missing observations and the systematic December 31 omission also limit interpretation.

Figure 3c: Monthly spectra of all three quantities for the longest consecutive run with defined intensity at both thresholds (August 1997–September 2005).

![](project_IIIc.png)

| Monthly series | C1.0+: strongest period (months) | Power | C5.0+: strongest period (months) | Power |
|---|---:|---:|---:|---:|
| Recorded count | 98 | 47.64 | 98 | 25.63 |
| Mean log flux | 12.25 | 7.10 | 5.16 | 5.32 |
| M1.0+ proportion | 4.45 | 8.53 | 2.58 | 8.27 |

Only the count peaks at 98 months exceed the nominal cutoff. Since that period equals the entire selected record, it is not sufficient evidence of a repeating 98-month cycle. No shorter-period intensity or proportion peak passes the threshold. This does not exclude shorter or intermittent periodicities. The 98-month sample is too short to establish an 11-year cycle, and monthly sampling cannot resolve periods shorter than approximately two months, including the approximately 27-day apparent solar rotation. No conclusion about those shorter timescales is made. The complete monthly run was selected to avoid imputation, not to represent all solar cycles.

### Conclusions and limitations

The two characteristics of the intensity distribution investigated in Part II show positive annual associations with recorded flare activity at C1.0, but those associations are no longer nominally statistically significant at C5.0. Part III shows pronounced long-term periodic structure in monthly recorded flare counts, broadly consistent with the solar cycle. The corresponding intensity and powerful-flare proportion spectra contain suggestive solar-cycle-scale peaks at annual resolution, but none meets the conservative nominal multiple-frequency cutoff. The shorter-period monthly comparison also does not establish significant intensity periodicities.

Taken together, the results suggest that changes in recorded flare occurrence are not necessarily accompanied by comparably strong changes in the intensity of individual flares. The sensitivity to the minimum intensity threshold cautions against interpreting the observed associations as a physical effect of solar activity. We have examined two summaries of the intensity distribution, not a formal comparison of the entire distribution. The hypothesis tests assume statistical models that may not account for solar-cycle dependence, variable detection sensitivity, incomplete observations or changing precision. More complete calibrated observations and a model that accounts for temporal correlations would be needed to draw stronger conclusions. No specific periodicity beyond the solar-cycle range has been established by this analysis.

# References

* Devore, J. L. (2012). *Probability and Statistics for Engineering and the Sciences*, 8th ed. Sections 7.3, 7.4 and Chapter 12.
* [Wheatland, 2000 — The Origin of the Solar Flare Waiting-Time Distribution](https://iopscience.iop.org/article/10.1086/312739).
* [Wheatland and Litvinenko, 2002 — Understanding Solar Flare Waiting-Time Distributions](https://scixplorer.org/abs/2002SoPh..211..255W/abstract).
* [Original data acquisition script](https://github.com/rweigel/stats/blob/main/project/flares/download.py).
* [HEK](https://www.lmsal.com/hek/).
* [NOAA GOES X-ray Flux](https://www.spaceweather.gov/products/goes-x-ray-flux).
* [NASA GOES Satellite Environment Data Description](https://hdrl.gsfc.nasa.gov/LWS_Space_Weather/GOES_Xray_descrip.html).

AI assistance: ChatGPT was used in comparative sections of the CSV Data. Part 3 Data Analysis and graphing, as well as the layout of the sections in the readme. 

Writing sections are handwritten with the exception of Grammarly being used for punctuation and cleanliness.
