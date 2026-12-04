# Review of *White rust methodology 2026-27, version 3* against the papers read

Prepared for: the PhD thesis "AI-based multimodal UAV sensing of white rust in Indian mustard" (Agricultural Physics, IARI).
Based on: the ORW (20 Nov), the v3 methodology PDF (design sections, Parts A and D, and the change and decision tables), and the 44 paper notes in `paper_notes.md`. Entry numbers like (#30) refer to that file.

---

## 1. What v3 already does well

v3 already includes most of the safeguards the papers lack:
- **Grouped 7:3 split by whole plots, fixed before the first flight**, with GroupKFold inside the training plots. This avoids the pseudo-replication that inflates Liu L. 2020 (#34, 98%), Guo 2021 (#30), Lin 2024 (#11) and Baranowski 2015 (#33).
- **Every selection step uses training plots only** (Rule 3/4), which avoids the selection leakage of #11, #30 and #39.
- **The calendar-and-crop baseline is compared against every sensor model.** This is the right answer to the time-confounding seen in Verma 2023 (#26), Lu 2025 (#15) and Jiang 2023 (#44).
- **The baseline flight at DAI −1 with ANCOVA (BACI logic)** gives each plot its own reference.
- **Confirmation leaves** (microscope and moist box at 2, 5 and 8 DAI) mean "pre-symptomatic" is defined by infection rather than by treatment. This is better than Baranowski (#33) and Yu 2021 (#35).
- **Co-registration without resampling**, with features at each camera's native GSD and fusion at subplot level. This avoids the nearest-neighbour upsampling in the ORW.
- **Weather is not a model input within a season.** That is correct: weather is the same for all plots on a date and only encodes the date (#26, #31, #39).
- **The leaf–canopy link (Part K) and the glasshouse level (Part N)** give the multi-scale chain that Yu 2021 (#35) and Revill 2020 (#37) show is informative.

The points below are what remains. They are ordered by how much they could change the conclusions.

---

## 2. Issues to resolve, by priority

### 2.1 (High) The fungicide schedule collides with the pre-symptomatic flights and confounds Objective 3
- **The problem.**
  - Step A1.2 sets the rule "spray the day after a flight, so that at least 5 days separate a spray from the next flight".
  - But the first Ridomil MZ spray is on **29 Dec**, and the pre-symptomatic flights are on **1, 4 and 7 Jan** (2, 5, 8 DAI). The 2-DAI flight is 3 days after that spray.
  - The next weekly spray (about 5 Jan, the day after the 4 Jan flight) falls 2 days before the 8-DAI flight.
  - With flights 3 days apart, the ≥5-day rule cannot hold during the pre-symptomatic window.
- **Why it matters.**
  - In that window, *only* the healthy block carries fresh metalaxyl + mancozeb residue. Mancozeb leaves a visible Mn/Zn dithiocarbamate deposit; metalaxyl is systemic.
  - The mock water spray controls wetting, not residue or fungicide physiology.
  - The healthy-versus-later-infected classifier can therefore separate the classes by *spray status*. Any "earliest detection day" result would be uninterpretable.
- **Fix.** Choose one or more:
  1. **Move the protective programme so no spray falls inside DAI −1 to 8.** Metalaxyl is systemic, with about 10–14 days of protection, so one Ridomil spray on about 26–27 Dec, *before* the baseline flight, can cover the whole pre-symptomatic window. Resume weekly sprays after the 8-DAI flight. The baseline flight then also records any residue effect.
  2. **Reinstate the v2 negative control** (inoculated subplots that never develop pustules), as an analysis-only check with no extra fieldwork. If the pre-symptomatic model calls never-infected inoculated subplots "later-infected" at the same rate as infected ones, it is detecting the block or treatment, not infection.
  3. **Add a spray-effect check in the glasshouse (Part N):** 4–6 healthy pots sprayed with Ridomil/mancozeb versus water, imaged at 1, 3 and 7 days after spraying. This directly measures the residue signature for each camera and costs few pots.
  4. **Placebo test at DAI −1:** train the pre-symptomatic pipeline to separate the healthy block from the inoculated block on baseline-flight data. Accuracy should be about chance (kappa ≈ 0). Report it.

### 2.2 (High) The healthy controls are one contiguous block with n = 1 per treatment
- **The problem.**
  - All 12 healthy plots sit in one block, 10 m from the inoculated block, with a single plot per sowing × variety combination.
  - Health status is therefore aliased with field position (soil, irrigation, border, edge shading in imagery). This is the plot = class weakness of Guo 2021 (#30).
  - With the 7:3 split, the test set holds only about 3–4 healthy plots, so healthy-class metrics rest on very few independent units.
- **Fixes, with no extra plots.**
  - **Split the healthy block into two half-blocks (6 + 6) at opposite ends of the field**, each ≥ 10 m from the inoculated block. That breaks the one-location alias at no extra cost.
  - Keep the DAI −1 ANCOVA. Also add the placebo test above for the whole post-symptomatic pipeline.
  - **Stratify the 7:3 split** so the test plots contain at least 1 healthy plot per variety. Report plot-bootstrap CIs (already planned) and the number of healthy test plots next to every metric.
  - For Objective 1 tests (ANOVA/Tukey in the ORW), use a **linear mixed model** with plot as a random effect and date as a repeated factor. Subplot-dates from one plot are not independent. v3 mentions mixed models only once.

### 2.3 (High) Flowering overlaps the disease window and is correlated with the treatments
- **The problem.**
  - Inoculation is at 20–41 DAS. Post-symptomatic flights run to mid-March, covering the whole flowering period.
  - Yellow petals dominate nadir reflectance: green and red up, blue absorbed, NDVI down (#43).
  - v3 keeps flowers in the crop mask on purpose and *records* flower share. But flowering date depends on **sowing date and variety**, which also drive severity (later sowing means more disease; #26, #31).
  - Without explicit control, a camera feature can "predict" DI because it tracks flowering.
- **Fixes.**
  - Compute a **flower-fraction feature per subplot and date** (NDYI = (G−B)/(G+B), HrFI or MYI on RGB or MS thresholds; #43).
  - Add flower fraction **to the calendar-and-crop baseline** (Step 2.9), so a sensor model must beat sowing date + variety + DAI + growth stage + flower fraction.
  - Report results **within the BBCH strata** (vegetative / flowering / pod). v3 codes these; make within-stratum test metrics a primary result rather than a supplement.
  - Run a sensitivity analysis with flower pixels **masked**: if accuracy holds, the signal is from leaves.
  - Use staghead (Part S) as the inflorescence-specific target, and treat flowering deficit versus the healthy plots of the same treatment as a candidate impact metric (#43).

### 2.4 (Medium) What the UAV sees versus what the label measures
- **The problem.**
  - Pustules form mainly on the **abaxial** leaf surface (#28). Local infection starts on **lower leaves**, with a vertical gradient (Singh et al. 2023, #24).
  - The subplot DI averages graded leaves including the lowest leaf (LL), which a nadir camera barely sees.
  - Lower-canopy diseases are a known blind spot of nadir sensing (sheath blight, #11).
- **Fixes.**
  - Keep the full DI, but also compute **DI_top** (upper visible leaves only, e.g. L3) as a second label. Report models against both. The gap tells you how much of the epidemic is visible from above.
  - On pre-symptomatic and early dates, record **adaxial chlorotic flecks** separately from abaxial pustules. The adaxial fleck is what the camera can see first.

### 2.5 (Medium) The latent period may be longer than 12 days in a Delhi January
- **The problem.**
  - The 9–12-day latent period (Pandey 2013) was measured at 18–20 °C.
  - Early-January field minimums at IARI are often 4–8 °C. Incubation is slower in the cold: Chatterjee 2022 reports 10–13 days at 18 ± 2 °C, already longer.
  - The fixed "first post-symptomatic flight at 12 DAI" may still be pre-symptomatic for some plots, and the pre-symptomatic set may be thinner than it could be.
- **Fix.**
  - Make the schedule **adaptive**: keep flying every 3 days (2, 5, 8, 11, 14 DAI…) until pustules are found on the confirmation leaves or graded leaves.
  - Label each subplot-date by its *own* status (already planned) and record degree-days since inoculation as the time axis for the "earliest detection" result.

### 2.6 (Medium) Too many selection stages for 33 training plots
- **The problem.**
  - The chain runs R² maps → SHAP-CARS → Relief-F → mRMR → VIF → Boruta → SFFS, for 4 cameras and 15 sensor sets.
  - Even with GroupKFold(3) over 33 plots, each fold trains on about 22 plots, which is easy to overfit with many sequential choices.
  - Stability is checked (1.6.6), which is good, but the final test on 15 plots is small.
- **Fixes.**
  - **Pre-register a simple index baseline** alongside the calendar baseline: one or two published or physically based indices (e.g. a Mahlein-type disease index, #41; red-edge indices like REDSI, #25; PRI, PSRI) in a logistic or ordinal model. The complex pipeline must beat this.
  - Report **selection frequency across folds** and use only features chosen in ≥ 2/3 of folds.
  - Count the multiple comparisons: 15 sensor sets × several models × 3 tasks. Present the comparison with plot-bootstrap CIs and treat differences of a few points as ties (as #30's "optimal 10 cm" should have been).

### 2.7 (Medium) Isolate and cultivar dependence
- Pustule pattern and size vary among Indian *A. candida* isolates (#28). Disease biochemistry varies by genotype (#38).
- v3 uses one Delhi isolate and three varieties (PM 26, Pusa Vijay, PM 37). Record the isolate source and keep a voucher.
- Report test metrics **by variety** to show the model is not variety-specific.
- **The farmers'-field test (A8) is the only out-of-site check, and it matters most.** Make sure the flagged patches span at least 2 varieties that differ from the IARI ones, and several sowing dates.

### 2.8 (Low, but useful for the ISRO interview) No satellite level
- The thesis stops at UAV; your interview document is "leaf to satellite". A low-cost add-on fits both.
- **Simulate satellite bands** (Sentinel-2 MSI and Resourcesat LISS-IV) from the UAV hyperspectral and ASD spectra using the published spectral response functions (Zheng 2018, #25). Test which of your selected disease features survive broadband simulation.
  - LISS-IV has **no blue, red-edge or SWIR band**, so the green–red–NIR subset will be weak (#22, #25).
- **Aggregate UAV maps to the 5.8 m and 10/20 m grids** and train satellite-scale models on the UAV maps (the two-stage calibration of Revill 2020, #37, and Jiang 2023, #44).
- If a Sentinel-2 overpass falls within ±1 day of a flight, compare directly. Expect better agreement after canopy closure (#37).

### 2.9 (Low) Wording and consistency checks
- The ORW has inconsistencies that v3 fixes (RGB GSD 0.8 cm, not 8.2; thermal 3.9 cm; specificity formula). Make sure the **ORW submitted to the Graduate School is updated to match v3**: dates, varieties (ORW: Varuna / Pusa Vijay / PM 38; v3: PM 26 / Pusa Vijay / PM 37), sowing dates, plot size (3 × 3 m versus 5 × 3 m), 72 versus 48 plots, and the grading scale.
- Concentration units: the ORW says "1.5 × 10⁵ mg/ml". It should be **zoosporangia mL⁻¹**.
- "I will develop RustQNet" (ORW): RustQNet is Deng et al. 2024's network for wheat stripe rust. Write "adapt RustQNet / DT-EDNet".
- The ORW background cites Abdulridha 2023 (wheat stem rust) and Terentev (wheat leaf rust) for pre-symptomatic **white rust** detection. They do not show that. Phrase it as the hypothesis your Objective 3 tests.
- Three white rust grading scales appear in the literature you use: Conn 0–6 (#27, #31), the AICRP 0–9 (#40) and 0–5 (#32). v3 states its class limits clearly; cite Conn et al. 1990 for the area diagrams and give the 0–9 mapping table once.

---

## 3. Paper → objective map (papers already read)

| Thesis component | Most useful papers (entry) | Lesson to carry over |
|---|---|---|
| Field design, inoculation, protection | Chattopadhyay 2011 (#31); Ram & Awasthi 2018 (#27); Dev 2019 (#28); Sanjana Veni 2024 (#42); Verma 2023 (#26); Bal & Kumar 2014 (#32) | Weather window and onset timing (about 42–57 DAS natural); protection is incomplete, so label from scores; the sowing-date effect is strong |
| Epidemiology and weather (Activity 1.9) | #31, #39, #29, #26, Singh 2023 intercropping (#24) | Use the rate of increase with lagged weather; leave-one-season-out; R² ≈ 1 claims are artefacts |
| Leaf-level spectra (Part L) | Mahlein 2013 (#41); Shukla 2023 mustard Alternaria (#23); Baranowski 2015 (#33); Das 2015 (#22) | Disease-specific index recipe (Relief-F → band search → transfer test); red edge 690–730 nm; avoid water bands for transfer |
| UAV hyperspectral, VI + texture | Guo 2021 (#30); Liu L. 2020 (#34); Yu 2021 (#35); Zhang 2020 GSD (#12); Yue 2019 texture (#13) | Texture helps late; GSD about 10 cm and resampled versus flown; ground→UAV loss of kappa |
| Thermal | Leinonen & Jones 2004 (#1); Zhang 2019 maize thermal (#2); Baranowski (#33) | Normalise with references (CWSI); the sign of the lesion temperature change depends on stage |
| Fusion | Yokoya 2017 (#18); Lu 2025 (#15); Xiao 2023 (#16); Zhao 2018 (#17) | Validate fusion on the downstream disease task; environment variables can encode time |
| Pre-symptomatic | Veys 2019 (#14); Alexandridis 2017 novelty detection (#21); Pantazi 2017 (#20) | One-class / novelty detection is an option when diseased early samples are scarce |
| Validation | Roberts 2017 (#7); Vickers & Altman 2001 (ANCOVA, read earlier) | Block / grouped CV; baseline as covariate |
| UAV → satellite (interview) | Zheng 2018 (#25); Revill 2020 (#37); Jiang 2023 (#44); Das 2015 (#22) | SRF simulation; two-stage calibration; no red edge on LISS-IV |
| Mustard flowering confound | #43 (four canola flowering papers) | Measure flower fraction; add it to the baseline; analyse within stage |
| Mustard image datasets | HDMLS (#36) | RGB leaf photos only; usable as a symptom reference, not for spectral claims |

---

## 4. Core references of v3 not yet read in this session (next to read)
These are cited as the basis of many v3 steps and are in your uploads:
- Ma et al. 2026, DT-EDNet rice blast (`92d396a1-IJAM_56_11_18.pdf`, probably). v3 treats it as the main reference.
- Mandal et al. 2022 and 2023, IARI rice blast (`6629da9b`, `704ee8e0`).
- Tian et al. 2021, asymptomatic rice blast (`4e21a416`).
- Lv et al. 2023, southern corn leaf blight (`cd8df9f0`).
- Mustafa et al. 2023, multi-level fusion for FHB (`c6940a3f`).
- Feng et al. 2022, wheat powdery mildew HS + thermal + RGB (`a6c83e3b`).
- Liu et al. 2024, UAV MS + thermal wheat powdery mildew (`5b5c4d80`).
- Deng et al. 2024, RustQNet (`bd87f64a`).
- Abdulridha et al. 2023, stem rust (`5fa4d3fb`).
- Zhang et al. 2014a, RS + meteorology for powdery mildew (`a2988b37`).
- Maimaitijiang et al. 2020 (`be26100e`).
- Nguyen et al. 2023 (`a0d24510`).
- Terentev et al. 2023 (`ec1d8286`).
- Zhang et al. 2024, tomato bacterial leaf spot (`05816038`).
- Yu et al. 2025, dual-branch rice sheath blight (`9b11754a`).
- Zhu et al. 2017, tobacco TMV with SPA (`191c0999`).
- Fei et al. 2023 (`5af7ba5d`).
- Blasch 2023 (`aa6dea05`), Poblete 2023 (`22d2ffef`), Yuan 2025 (`edcc6fe2`).
