# Sleep duration and health: an observational analysis

Do people who sleep longer report less stress, and does the gap survive once you account for age, gender, occupation and BMI? This project answers that with effect sizes, confounder adjustment and a check for repeated records.

**Result:** in this dataset, each extra hour of sleep goes with a stress score 1.9 points lower (95% CI 1.7 to 2.1), and adjusting for age, gender and occupation barely changes that. The heart rate gap shrinks from 3.2 to 1.9 bpm per hour once BMI is included as well.

The data is synthetic and nobody was assigned to a sleep duration, so these are associations within a practice dataset. They are not evidence that sleeping more improves health.

![Association per extra hour of sleep, with and without adjustment](images/adjusted_estimates.png)

## Results

Difference in each outcome per extra hour of sleep, with 95% confidence intervals, for the 132 unique profiles:

| Outcome | Unadjusted | Adjusted for age, gender, occupation | Also adjusted for BMI |
|---|---|---|---|
| Stress level (points) | -1.86 (-2.03 to -1.69) | -1.89 (-2.09 to -1.70) | -1.90 (-2.13 to -1.67) |
| Heart rate (bpm) | -3.19 (-4.06 to -2.32) | -2.55 (-3.48 to -1.61) | -1.86 (-2.48 to -1.24) |
| Quality of sleep (points) | 1.42 (1.30 to 1.55) | 1.19 (1.03 to 1.35) | 1.08 (0.92 to 1.24) |
| Physical activity level | 7.10 (1.21 to 12.99) | 7.51 (2.44 to 12.59) | 8.52 (2.81 to 14.22) |

Physical activity has the least certain estimate. Its unadjusted interval includes zero when all 374 rows are used.

A simpler comparison splits people at the median sleep duration. Hedges' g is the gap between the groups in standard deviations:

| Outcome | Hedges' g, 132 unique profiles | Hedges' g, all 374 rows |
|---|---|---|
| Stress level | -1.86 (-2.27 to -1.45) | -1.72 (-1.96 to -1.48) |
| Heart rate | -0.84 (-1.20 to -0.48) | -0.84 (-1.05 to -0.63) |
| Quality of sleep | 2.36 (1.92 to 2.80) | 2.43 (2.17 to 2.70) |
| Physical activity level | 0.83 (0.47 to 1.18) | 0.74 (0.52 to 0.95) |

The gaps are about the same size either way, but the repeated rows make the intervals look narrower than they should. All the numbers are in [`results/`](results).

## How it works

```mermaid
flowchart TD
    csv[("Kaggle CSV<br/>374 rows")] --> load["Merge BMI labels,<br/>flag identical profiles"]
    load --> unique["Main results<br/>132 unique profiles"]
    load --> all["Robustness check<br/>all 374 rows"]
    unique --> analysis
    all --> analysis

    subgraph analysis ["Run on both versions"]
        groups["Median split<br/>Hedges' g"]
        models["Regression models<br/>unadjusted,<br/>adjusted,<br/>adjusted + BMI"]
    end

    analysis --> results[("Result tables<br/>results/")]
    analysis --> figure["Figure from the<br/>main results"]
```

`main.py` runs every step. The regressions use HC3 standard errors for the unique profiles and clustered ones for all rows.

## Choices behind the analysis

- **It is not an A/B test.** The first version of this project called it one. Splitting people by how long they already sleep is not random assignment, so the groups also differ in age, job and BMI.
- **Repeated rows are counted once.** Ignoring the ID column, only 132 of the 374 rows are distinct, and one profile appears 13 times. The main results use the distinct profiles. A second run keeps every row and clusters the standard errors by profile.
- **Effect sizes replace the ranking by t-statistic.** A t-statistic grows with sample size, so it can't say which gap is largest.
- **Sleep stays continuous in the models.** A median split treats 7.1 and 7.2 hours as different and 7.2 and 8.5 as the same.
- **BMI gets its own model.** It could be a confounder, or it could be a result of sleep, in which case adjusting for it hides part of the association. Showing both leaves that visible.
- **Obesity stays a separate BMI group.** It covers only 7 profiles, but their mean heart rate is 84 bpm, against 72 for overweight and 70 for normal. Merging it with overweight would cut the heart rate estimate to about 1.0 bpm.

The models are linear regressions with HC3 robust standard errors. The p-values in `results/` include a Holm correction for testing four outcomes.

## Limitations

- The data is synthetic. LSE's data science course [describes it that way](https://lse-dsi.github.io/DS202/2025-2026/autumn-term/assessments/w08-summative-model-solution.html), and the many identical profiles fit that.
- It is a single snapshot, so it can't show whether short sleep comes before stress or the other way round.
- Caffeine, shift patterns, income and medical history are not recorded, so they can't be adjusted for.
- Stress and sleep quality are ratings, treated here as numeric.
- Some occupations barely vary in sleep duration, so they add little to the adjusted estimates. Occupations with fewer than five profiles are pooled.

Answering the causal question would take a randomised trial, for example a sleep extension programme with stress measured before and after.

## Run it

You need [uv](https://docs.astral.sh/uv/). The dataset is in the repo, so no Kaggle account is needed.

```bash
git clone https://github.com/cerenkasap/sleep-ab-test.git
cd sleep-ab-test
uv sync
uv run python main.py   # writes results/ and the figure above
uv run pytest
```

| Path | Contents |
|---|---|
| `src/analysis.py` | Data preparation, effect sizes and models |
| `src/plots.py` | The figure |
| `notebooks/eda.ipynb` | Exploratory charts |
| `tests/` | Includes a simulation where adjustment has to remove a known confounder |

## Dataset

[Sleep Health and Lifestyle Dataset](https://www.kaggle.com/datasets/uom190346a/sleep-health-and-lifestyle-dataset) by Laksika Tharmalingam, on Kaggle.
