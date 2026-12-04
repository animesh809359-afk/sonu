# Review of the final advisory-committee deck (2026-27, 45 slides)

File reviewed: `White_rust_advisory_committee_2026-27_50_slides_1.pptx` (45 slides; text, tables and speaker notes).
Checked against: v3 methodology, `review_of_v3_methodology.md`, the paper notes, and the decisions pasted from the other session (calendar and crop baseline kept out of the deck; pseudo-image networks used for Tasks A and B only; weather not used as a model input).

**Confirmed clean.** No M0, ΔS, "calendar" or Meyer (2018) text remains. S32, S37, S41 and S42 read as intended. S35 limits DT-EDNet and its three comparison networks to Tasks A and B, which matches the network script. The arithmetic of the data inventory is correct for UAV, ASD and DI (S17). The layouts are also balanced: every block (1–12, 13–24, 25–36, 37–48) holds all 12 treatments once, in both the field and the pot layout.

---

## A. Design issues still open (from the v3 review)

| # | Issue | Where | Status in the deck | What to do |
|---|---|---|---|---|
| A1 | **How the healthy plots are kept healthy.** In v3 this is a Ridomil MZ spray on 29 Dec, then weekly. | none | **The deck does not mention a spray at all.** The committee will ask how plots 1–12 stay free of disease for 75 days, 10 m from the inoculated plots. | State the method and its dates. If it is the v3 schedule, the 29 Dec spray falls on the baseline flight (DAI −1). The weekly spray then falls between the 4 Jan and 7 Jan flights. Either change would fix it: one systemic spray around 26–27 Dec and no spray from DAI −1 to 8, or a placebo (water) spray on the inoculated plots. See review §2.1. |
| A2 | **The healthy block is spatially separate.** Plots 1–12 form one strip behind a 10 m buffer, so health status is aliased with location. | S8, S9 | Unchanged | At least say so as a limitation. The DAI −1 balance test (S31) partly covers it, but only for features measured on that date. Use StratifiedGroupKFold (health × sowing date) so that every inner fold has healthy plots; with 8 healthy training plots, a plain GroupKFold(3) can leave a fold with only 1–2. |
| A3 | **Flowering confound.** S20 says "flowers kept", but the crop mask is **NDVI > 0.6**. Yellow petals have high red reflectance and an NDVI of about 0.2–0.4, so most flower pixels are dropped anyway. The share dropped changes with stage, so the mask itself varies with date and sowing. | S20 | Contradiction | Either (a) mask = (NDVI > 0.6 AND SAM mustard) OR flower class (NDYI or HrFI), which really keeps the flowers, or (b) say that flowers are excluded. In both cases, record the flower fraction per subplot and date, and report results by growth stage (S38 already lists stage strata). With the calendar baseline gone from the deck, this is now the only control for flowering shown to the committee. |
| A4 | **Confirmation leaves only from the 12 healthy plots.** | S13 | Narrower than v3 | Healthy plots only show that there was no escape infection. The pre-symptomatic label "later-infected" also needs latent infection confirmed in inoculated leaves, e.g. by staining or microscopy on R1 leaves at 2, 5 and 8 DAI, as in v3. |

## B. Inconsistencies inside the deck (easy fixes)

1. **The S27 and S28 speaker notes contradict each other.**
   - S27 note: "483 reflectance bands → 280 bands on a 6-nm grid (VNIR averaged into 6-nm bins, SWIR as recorded)".
   - S28 note: "Reijith sir advised to take the native wavelength only, no 6 nm bin".
   - The slide bodies still say 483 (S20, S27), 966 = R + FD (S30), ≈1055 (S21) and "GLCM of all 483 bands = 3864" (S29). Settle on one version and update all five slides.
2. **The multispectral feature count is wrong.** S21 says 67. From S30 it is 5 bands + 12 indices + 1 best ND = 18 spectral, plus 40 texture, = **58**.
3. **The ASD leaf count.** S13 gives 576 leaves per date over 14 dates (576 + 1728 + 5760 = 8064). S17 gives 13 dates and 7488. Either add the baseline row to S17 or say in S17 that the baseline leaves are excluded.
4. **Net-house physiology dates.** S16 gives 8, 19, 40 and 61 DAI; S43 gives 8, 19, 33 and 47 DAI.
5. **"Net house" or "glasshouse".** S6, S15, S16, S17 and S44 say net house. S3, S19 and S43 say glasshouse, and S15 says "Place: Glasshouse". Use one name.
6. **Field and pot layouts differ in block R3.** Plots 38, 41 and 42 (field D4V3, D4V1, D4V2) and plots 45, 46 and 47 (field D1V2, D1V3, D1V1) have D1 and D4 swapped in the pot layout. Both are valid randomisations, but if the pot layout is meant to copy the field, one of them is wrong.
7. **The field test plots cover 10 of the 12 treatments.** With the field layout, the 11 inoculated test plots include D1V3 twice (25 and 46) and miss D1V1 and D4V3. With the pot layout, plot 46 is D4V3, so the same IDs cover 11 treatments. This suggests the test IDs were chosen on the pot labels.
   - Fix: swap plot **46 → 38** (field D4V3, R3). The field test set then covers 11 treatments with 3, 3, 3, 2 plots by sowing date. Do this before the first flight, because the rule says the test set is fixed.
8. **The net-house test set differs from the field.** S43 uses "test pots 13–24 + 4, 5, 8", which is the whole R1 block plus 3 healthy pots. The field uses 4 healthy + 11 inoculated spread over the blocks. Use the same IDs as the field, which is possible because the layouts match. One whole replicate block as the test set confounds the test with bench position.
9. **Staghead plants.** S41 says "5 tagged plants" per plot, but S12 tags 5 per subplot, i.e. 20 per plot. State which.
10. **Units in S31 Objective 3.** It says "healthy vs later-infected **subplots**; plot means of all 48 plots". Choose one unit. If the analysis uses plot means, inoculated plots in which some subplots never became infected need a rule: exclude them, or keep them as inoculated.

## C. Method details worth tightening

- **Thermal "Δ healthy" (S21, S30) and the healthy baseline of Objective 3 (S40).**
  - Compute the healthy reference from the healthy *training* plots only, and leave the plot itself out: a healthy plot that sits in its own reference has its Δ pulled towards 0. That is a feature built using the label.
  - Also, S30 says the normalised temperatures are "always kept (not screened)", but they then enter VIF < 10. State whether they are exempt from VIF.
- **CTR = canopy / air temperature.** A ratio of Celsius temperatures depends on the zero point of the scale. With air at about 12–15 °C in January, a 1 °C change moves CTR noticeably. Use kelvin, or drop CTR and keep CTD and NRCT.
- **TTFI search (S29).** (TFa + TFb)/TFc and TFa·TFb/TFc are symmetric in a and b, so only 60 of the 120 ordered triplets are distinct for each. The real number of candidates is 60 + 60 + 120 = 240. Also, GLCM correlation can be negative or near 0, so it is unstable as a denominator. Exclude it from TFc, or add a small constant.
- **Specificity in Objective 3 (S39).** The test set has 4 healthy plots, i.e. 16 subplots, all from one block. Specificity and AUC at 2, 5 and 8 DAI will have wide plot-bootstrap intervals. Report them with the CIs, and add a secondary nested grouped CV over all 48 plots, labelled as secondary.
- **Net-house infection conditions (S15).** "Polythene cover for 3 days, RH 80–90%, 19 °C" matches the *A. candida* protocol of Pandey et al. (2013): 80–90% RH for 72 h at 18–20 °C, which produced infection. Cite it on the slide. *(Corrected: an earlier version of this review called it too dry.)* For true-leaf inoculation, misting at cover-up to keep free water on the leaves is an optional safety margin.
- **Hyperspectral camera at 1.0 m in the net house (S43).** If the HS camera is a push-broom, it needs a linear stage or a scanning mount. Say how the image is acquired.
- **LAI (S6, S13).** The deck has 10 physiology parameters, without LAI (v3 had 11). Canopy reflectance depends strongly on LAI and canopy cover. Keep LAI, or at least compute canopy cover from the RGB mask, so that S31 can separate the infection effect from a thinner canopy.

## D. Notes on the pasted decisions

- **Poster Fig. 7: pseudo-image networks shown as "not run" for R².** Do both: label the panel "classification only", and add the caption sentence "pseudo-image networks were used for classification (Tasks A and B) only, as in Ma et al. (2026)". A label without the reason invites the question.
- **Weather.** Agreed: it should not be a model input with one station and one season. Two cautions:
  - CTR, as above.
  - The rate-versus-weather analysis has only 10 serially correlated intervals. Present it as descriptive; a Spearman p-value will not mean much.
- **Calendar and crop baseline (final methodology file only).**
  - M0 cannot separate healthy from inoculated plots of the same treatment and date. ΔS and the within-treatment concordance are therefore dominated by the healthy-block versus inoculated contrast, which is the location confound in A2.
  - Also report the within-treatment check on the **inoculated plots only**, where the cameras must rank severity rather than block membership.

## E. Addendum after reading the remaining papers (entries 45–87 in `paper_notes.md`)

1. **Mock inoculation, already in v3:** the visual methodology deck (slide 10) has a water spray on the healthy block at inoculation, and (slide 11) a mock water spray on the inoculated block whenever the healthy block gets fungicide. **The final deck does not show either; add one line to S8 or S11.** For reference, the reason it matters: water plus the same surfactant, sprayed and covered the same way on 30 Dec (or 6 Jan in the net house). Then the DAI −1 to 8 contrast measures infection, not handling or leaf wetness (Zhang X. et al. 2024; Yu H. et al. 2025).
2. **Confirm latent infection in inoculated leaves** at 2, 5 and 8 DAI, by microscopy or staining. Healthy leaves alone are not enough (Zhang X. et al. 2024 used pathogen counts).
3. **Isolate.**
   - A Delhi isolate gives small pustules (0.5–1.5 mm) and a lower disease index (Pandey et al. 2013), so low-severity detection will be hard; the S37 low-severity check is important.
   - The Bharatpur test involves a different isolate (larger sporangia) as well as different varieties and weather. Name it as a domain shift.
4. **Leaf wetness:** the IARI station has no leaf-wetness sensor (S13). Add one canopy LWD sensor, or estimate LWD as hours with RH ≥ 90%, and say so (Gleason et al. 2008).
5. **Leave-time-out check (optional):** train on early post-symptomatic dates and test on later ones, to show the model does not just learn the date (Meyer et al. 2018).
6. **Specificity:** record *Alternaria* blight, aphids and frost in the field book, and check whether the WRI and DSF also respond to them (Zhang J. et al. 2012; Shukla et al. 2023).
7. **MTD (S21):** it was the only thermal parameter unrelated to severity in Mahlein et al. (2019). Keep it, but expect it to drop out.
8. **Calibration:** use at least two reflectance panels per flight and log irradiance (Aasen et al. 2018).
9. **S41 citations:** Moshou et al. (2005) is yellow-rust leaf detection by sensor fusion, not staghead detection. Cite it for fusion only.
10. **Objective 3 (S40):** for the inferential test, pre-specify ANCOVA (Vickers & Altman 2001). For prediction, consider a third version with both x(date) and x(DAI −1) as inputs.

## F. Visual methodology deck (v3, 54 slides) compared with the final deck

The visual deck (`a9e64b48`) was read in full. It is the more detailed v3 plan. Where the final deck differs, decide which is intended and make the two consistent.

| Topic | Visual deck (v3) | Final deck | Comment |
|---|---|---|---|
| Healthy-plot protection | Slide 11: Ridomil MZ 0.25% or mancozeb 0.2% (alternating). First spray **29 Dec, after the baseline flight**, then on the day after each flight, with "≥ 5 days to the flight" and a mock water spray on the inoculated block. Slide 10: water spray on the healthy block at inoculation | Not shown | Show it. **Conflict:** a spray on 29 Dec is only **3 days** before the 1 Jan (2 DAI) flight, against the plan's own ≥ 5-day rule. A spray the day after the 1 Jan and 4 Jan flights would also be 2 days before the next flight. For DAI −1 to 8, either spray before the baseline (around 26 Dec) and not again until after 7 Jan, or accept the residue and say so. Slide 15 says "no spray-effect check", which makes this more important |
| Confirmation leaves | Slide 16: 12 healthy + **12 R1** plots; microscope, moist box, optional PCR | S13: healthy plots only | Restore the R1 plots: they are what confirm latent infection |
| Physiology parameters | 11, including **LAI (LAI-2200C)** (slides 12, 31) | 10, LAI dropped | Keep LAI if the instrument is available (canopy-structure confound) |
| Net-house sowing interval and inoculation | Slide 49: sowing at **10-day** intervals; inoculation **4 Jan 2027** at 50/40/30/20 DAS; **10-µL droplets on the adaxial surface** | S15: **7-day** intervals (26 Nov to 17 Dec); inoculation **6 Jan 2027**; method not stated | Choose one. Ages 41/34/27/20 days (final deck) match the field, which is better for the plant-vs-field comparison. State the inoculation method. Field plants are sprayed on both surfaces, while droplets on the adaxial surface differ; pustules mainly form abaxially, so score both surfaces |
| Net-house dates | Slide 49: 10 dates to 47 DAI | S16 and S17: 14 dates to 75 DAI (672 = 48 × 14) | The S43 physiology dates (8, 19, 33, 47) belong to the 10-date plan; S16 (8, 19, 40, 61) belongs to the 14-date plan |
| Net-house test pots | Slide 50: 13–24 (R3) + healthy 4, 5, 8; no deep networks (198 training plant-dates) | S43: same | As noted in B8, one whole block as the test set confounds bench position; consider the field IDs |
| Flowers | Slide 19: "flowers stay in the spectrum; growth stage enters the **calendar and crop baseline**" | Baseline removed from the deck | With the baseline gone, the deck has no flowering control except stage strata. Add a flower-fraction covariate or a stratified result (A3) |
| Folds and validation plots | Slide 21 lists the GroupKFold(3) folds; slide 8 lists the 11 network-validation plots | Not listed | **Checked:** the folds partition the 33 training plots exactly, never touch a test plot, and hold 2/3/3 healthy plots. The validation plots are all training plots. Minor: the validation set has only **one PM 37 (V3) plot**, and fold 2 has only one D2 plot. Fine, but early stopping is driven mostly by V1 and V2 |
| Field layout labels | Slide 8: R3 = 13–24, R2 = 25–36, R1 = 37–48 | Same | Consistent. Note that "R1 plots" for confirmation leaves are therefore plots 37–48 |
| Glasshouse vs net house | "Glasshouse" throughout | Mixed | Use one name (B5) |
