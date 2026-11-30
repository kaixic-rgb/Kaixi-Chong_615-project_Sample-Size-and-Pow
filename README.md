# Interactive Sample Size, Power, and Study Design Explorer

A Streamlit planning tool for investigators and biostatistics students working
with a continuous endpoint in an independent, two-arm study. Built for
University of Michigan BIOSTAT 615, Track A.

**Deployment:** Community Cloud is pending repository-owner authentication.
Use the fresh-clone instructions below while deployment is pending.

[Statistical specification](SPEC.md) · [Verification report](VERIFICATION.md) ·
[Agentic coding log](AI_USAGE.md) · [Developer instructions](AGENTS.md)

## Run from a fresh clone

Install Python 3.12, then run:

```bash
git clone https://github.com/kaixic-rgb/Kaixi-Chong_615-project_Sample-Size-and-Pow.git
cd Kaixi-Chong_615-project_Sample-Size-and-Pow
python -m venv .venv
```

On Windows, use `py -3.12 -m venv .venv` if `python` points to a different
version. Activate with `.venv\Scripts\Activate.ps1` in PowerShell or
`source .venv/bin/activate` on macOS/Linux. Then run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed by Streamlit. The app needs no credentials,
participant data, or secrets. Scenario rows are saved in the active Streamlit
session, so download the CSV before closing or reloading the page.

## Compare recruitment plans under uncertain effects

1. Start with **Calculate Sample Size**. Enter a mean difference of 0.5 and a
   common SD of 1 (or Cohen's d = 0.5), alpha = 0.05, target power = 0.80,
   and expected dropout = 10%. The app returns **64 analyzable per arm**,
   power **0.801460**, and a recruitment goal of **72 per arm**.
2. In **Effect-size sensitivity and power heatmap**, choose a plausible range
   such as 0.35–0.65. Compare power at the chosen analyzable n with the
   minimum integer n at each sampled effect. Heatmap dots mark evaluated
   designs that meet the target. Edit the n range to reflect capacity.
3. Save Conservative, Expected and Optimistic scenarios. Their editable
   starting effects at d = 0.5 are 0.4, 0.5 and 0.6. At 10% loss, the
   corresponding recruitment plans are **112, 72 and 50 per arm**. Use
   **Fixed n** in a scenario to assess a recruitment-constrained design
   after deciding how many analyzable participants are feasible. Download
   the CSV to share inputs, both sample sizes, and the test assumptions.
4. Open **Monte Carlo validation** and run 10,000 replications with seed 615.
   Compare the empirical and theoretical rejection rates under d = 0.5
   and under the null. The Wilson interval describes simulation sampling
   uncertainty.

## Why use this workflow?

The design decision is often whether to recruit for a smaller plausible
effect or accept lower power if staffing is fixed. The explorer puts effect
uncertainty, an analyzable capacity range, and a recruitment schedule in
one place. The example above shows the cost of protecting against d = 0.4
instead of planning only for d = 0.5.

| Tool | Documented capabilities and role |
| --- | --- |
| G*Power | A desktop tool with a broad library of tests, sensitivity and criterion analyses, graphics, and an allocation-ratio input for the independent two-sample t test. It is a good choice when a study needs different statistical tests or allocation. [Faul et al. (2007)](https://www.psychologie.hhu.de/fileadmin/redaktion/Oeffentliche_Medien/Fakultaeten/Mathematisch-Naturwissenschaftliche_Fakultaet/Psychologie/AAP/Publikationen/2007/Faul_Erdfelder_Lang_Buchner__2007_.pdf) |
| statsmodels | Python functions for pooled independent t-test power and for solving for one unknown parameter, including allocation ratio. The power class also documents a plotting API. It fits scripted design workflows and serves as an ordinary-case numerical comparison here. [Power](https://www.statsmodels.org/stable/generated/statsmodels.stats.power.TTestIndPower.power.html) · [Solve](https://www.statsmodels.org/stable/generated/statsmodels.stats.power.TTestIndPower.solve_power.html) · [Plot](https://www.statsmodels.org/stable/generated/statsmodels.stats.power.TTestIndPower.plot_power.html) |

Documentation consulted November 30, 2026. The comparison describes product
fit based on documented capabilities.

## Methods and limits

With n analyzable participants per arm, the pooled t test has 2n − 2
degrees of freedom and noncentrality d × sqrt(n/2). Power sums both
rejection tails of the noncentral t at the central t critical value.
Bounded doubling and integer binary search find n, then check it against
the immediately smaller integer when n > 2. The cap is 1,000,000 per arm.
At zero effect, the rejection probability equals alpha. [SciPy noncentral t reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.nct.html)

Recruitment per arm is ceil(n / (1 − dropout)). UI dropout is capped at
95%. Expected-loss inflation cannot guarantee retained n or account for
informative missingness. Power calculations assume independent normal
observations, a common population SD, and 1:1 allocation. The design
scope is a pooled two-sided independent t test.

The Monte Carlo engine uses an independent normal mean-difference statistic
and chi-square pooled-variance statistic. Their ratio has the same
distribution as the test statistic computed from generated individual
observations under the model. At most 4,096 draws are processed per chunk
and at most 100,000 are accepted per check. The app reports the
Monte Carlo standard error and 95% Wilson interval.

## Test and deploy

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pip check
```

The repository includes a GitHub Actions test workflow. For Community Cloud,
choose **Create app**, then **Yup, I have an app**, and enter:

| Setting | Value |
| --- | --- |
| Repository | `kaixic-rgb/Kaixi-Chong_615-project_Sample-Size-and-Pow` |
| Branch | `main` |
| Main file path | `app.py` |
| Python in Advanced settings | `3.12` |

Use the public app setting and verify the resulting URL in a signed-out
browser. [Official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Credits and license

Kaixi Chong started the calculator and supplied the project design and
handoff. OpenAI Codex contributed to the explorer implementation and
verification. The app uses SciPy, NumPy, Altair and Streamlit, with
statsmodels and pytest for verification. Examples are hypothetical and
require no external dataset. Original project code is available under the
[MIT License](LICENSE). Dependencies retain their respective licenses.
