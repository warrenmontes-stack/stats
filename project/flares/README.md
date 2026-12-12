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

Wheatland (2000) investigated the distribution of waiting times between flares. In contrast, this project focuses on the distribution and time dependency variation of individual flare intensities, in addition to recorded occurrence rates.

The analysis compares the proportion of high-intensity flares (M and X) among recorded events with flux at or above C1.0 across objectively defined activity levels. For a given activity group, the estimated proportion is

$$
\hat{p}=\frac{N_M+N_X}{N_C+N_M+N_X},
$$

where the counts refer only to events meeting the minimum flux threshold. Confidence intervals and error bars will describe uncertainty in these estimates. The initial hypotheses are

$$
H_0: p_{\mathrm{high}}=p_{\mathrm{low}},
$$

$$
H_a: p_{\mathrm{high}}\neq p_{\mathrm{low}}.
$$

Correlation and Fourier analysis are also planned to investigate relationships between occurrence and intensity and identify periodicities beyond the approximately 11-year solar cycle. The activity definition, treatment of temporal dependence and observation gaps, uncertainty methods, sensitivity to intensity thresholds, and significance testing procedure will be specified before interpreting the statistical results.

## Results

*Statistical results pending. The figures above are exploratory, not formal hypothesis tests.*

# References

* [Wheatland, 2000 — The Origin of the Solar Flare Waiting-Time Distribution](https://iopscience.iop.org/article/10.1086/312739)
* [Wheatland and Litvinenko, 2002 — Understanding Solar Flare Waiting-Time Distributions](https://scixplorer.org/abs/2002SoPh..211..255W/abstract)
* [Original data acquisition script](https://github.com/rweigel/stats/blob/main/project/flares/download.py)
* [HEK](https://www.lmsal.com/hek/)
* [NOAA GOES X-ray Flux](https://www.spaceweather.gov/products/goes-x-ray-flux)
* [NASA GOES Satellite Environment Data Description](https://hdrl.gsfc.nasa.gov/LWS_Space_Weather/GOES_Xray_descrip.html)


AI assistance: ChatGPT was used in comparative sections of the CSV Data. Reviewed manually.
