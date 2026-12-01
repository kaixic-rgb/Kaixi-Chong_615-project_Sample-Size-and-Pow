# Verification report

Checks performed November 30, 2026 on Windows using Python 3.12.14,
NumPy 2.2.6, SciPy 1.15.3, statsmodels 0.14.4, pytest 8.3.5,
Streamlit 1.67.0 and Altair 6.3.0. The baseline used the original
Streamlit 1.45.1 and Altair 5.5.0 pins.

## Automated and browser checks

| Check | Observed result |
| --- | --- |
| Baseline `python -m pytest -q` at `99d877d` | 57 passed, one Altair theme deprecation warning |
| Explorer `python -m pytest -q` | 78 passed, including eight Streamlit AppTests |
| Clean local clone, virtual environment and `python -m pip install -r requirements.txt` | Runtime dependency installation succeeded |
| `python -m pip check` | No broken requirements |
| `python -m pip_audit -r requirements.txt` | No known vulnerabilities reported after the dependency update |
| Local Edge browser | Rendered the charts and default design, changed dropout to 10%, added a scenario, downloaded its CSV and verified recruitment in the file, then ran the alternative and null simulations |
| GitHub Actions | Passed on Linux/Python 3.12 for baseline `99d877d` and [explorer release `a2fe713`](https://github.com/kaixic-rgb/Kaixi-Chong_615-project_Sample-Size-and-Pow/actions/runs/46483247137) |
| Community Cloud | Public deployment from `main` using `app.py` on Python 3.12. [Live app](https://biostat615-study-design-explorer.streamlit.app/) |

The GitHub workflow can be viewed on the
[Actions page](https://github.com/kaixic-rgb/Kaixi-Chong_615-project_Sample-Size-and-Pow/actions).
The hosted app opened in a separate signed-out browser session. The default design showed 64 analyzable participants per arm and power 0.801460. The hosted smoke test also exercised the dropout control, fixed-size power mode and a 10,000-replication simulation. CSV download was verified locally.

## Numerical checks

Compared the power engine with `TTestIndPower.power` on all 72 combinations
of n in {4, 10, 30, 64, 100, 500}, Cohen's d in {0.1, 0.25, 0.5, 1},
and alpha in {0.01, 0.05, 0.10}. The maximum absolute difference was
1.11 × 10⁻¹⁶. Both libraries may share distribution code, so the suite also
checks two extreme probabilities by integrating conditional normal
probabilities over a chi-square distribution, independently of
`scipy.stats.nct`.

| n per arm | d | alpha | Probability | Calculator | Quadrature |
| ---: | ---: | ---: | --- | ---: | ---: |
| 50 | 0.5 | 1e-12 | Rejection | 4.1003474703e-7 | 4.1003474743e-7 |
| 20 | 3.0 | 0.05 | Non-rejection | 1.7752466164e-13 | 1.7747941148e-13 |

The test compares with relative tolerance 5e-5 and absolute tolerance 1e-15.
For the second case the displayed beta is computed from 1 minus the
double-precision power, which limits relative accuracy when beta is tiny.

For d = 0.5 and alpha = 0.05:

| Target | Minimum integer n per arm | Power at n−1 | Power at n |
| ---: | ---: | ---: | ---: |
| 80% | 64 | 0.7951683381 | 0.8014595579 |
| 90% | 86 | 0.8998940794 | 0.9032299800 |

## Demonstration results

The default design with 10% dropout shows 64 analyzable and 72 recruits
per arm. With alpha = 0.05 and 80% target, the Conservative (d = 0.4),
Expected (d = 0.5) and Optimistic (d = 0.6) scenarios require 100, 64
and 45 analyzable participants per arm, respectively. Those become
112, 72 and 50 recruits per arm.

The reproducible simulation at n = 64, alpha = 0.05 and 10,000 draws per
check produced:

| Effect | Seed | Rejections | Empirical | Theoretical | MCSE | Wilson 95% |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| d = 0.5 | 615 | 7,989 | 0.7989 | 0.801460 | 0.004008 | [0.790930, 0.806641] |
| Null | 616 | 514 | 0.0514 | 0.050000 | 0.002208 | [0.047242, 0.055903] |

The browser reported about 0.002 seconds locally for these simulations.
Timing is a measurement on one machine. Seeded tests also check large n
without participant-sized allocations, using a five-theoretical-MCSE
agreement threshold to avoid fragile stochastic assertions.

## Student review and video outline

- Spend about one minute describing the decision faced by an investigator
  with uncertain effect size and a limited recruitment budget.
- Spend about three minutes on the README walkthrough. Show both effect
  inputs, the heatmap, the three recruitment plans and a real CSV export.
- Spend about two minutes on the pooled t calculation, the n and n−1
  check, the simulation results and one actual agentic workflow episode.
- Close with assumptions and limitations. Check that the public app opens
  signed out and personally reproduce the example before recording.
- Submit the GitHub repository URL and the separately hosted video URL to
  the corresponding Canvas assignments as Website URLs by December 17,
  2026 at 3:30 p.m. ET. The video needs at least three minutes of audible
  narration. Use public or unlisted YouTube, or a U-M Google Drive MP4
  available to the University of Michigan as Viewer. Keep the video
  accessible through December 31, 2026.

## December 1 final acceptance

Fresh-clone acceptance was run on the application at `9523ec1` with
Python 3.12.14. In a new virtual environment, the runtime and development
requirements installed, pip check found no broken requirements, and all
78 tests passed. The runtime dependency audit reported no known
vulnerabilities. The 72 statsmodels comparisons, two quadrature checks,
integer minimality, and seeded simulation were reproduced.

A new signed-out browser context reached the live app through Streamlit's
anonymous redirect, without credentials. Browser checks exercised the
calculator and design views, and the scenario CSV was downloaded and parsed.
The default demonstration and its statistical assumptions remain as
described above. The application code was kept at the tested revision.
