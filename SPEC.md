# Interactive Sample Size, Power, and Study Design Explorer

BIOSTAT 615 Track A. Help investigators planning independent two-arm studies
with a continuous outcome choose a design under uncertainty about the effect
size and expected retention.

## Statistical model

Independent normal observations, a common population SD, 1:1 allocation
and a two-sided pooled t-test. Use the magnitude of Cohen's d or the absolute
mean difference divided by SD. For n analyzable participants per arm, the
degrees of freedom are 2n-2 and the noncentrality is d times sqrt(n/2).
Sum the two noncentral t rejection tails at the central t critical value
obtained with the inverse survival function at alpha/2. At d=0 power equals
alpha. Both input formats and both calculation modes use the same model.

Search integer n from 2 through 1,000,000 using bounded doubling and binary
search. Verify the solution at n and n-1 (when n>2). Validate finite inputs,
positive SD and 0 < alpha < target < 1. Surface numerical failures and
targets that cannot be attained within the cap.

## Planning workflow

- Compare required integer n and achieved power across a configurable effect
  range. Hold alpha and target fixed for n, and selected n fixed for power.
- Compute a bounded d-by-n heatmap with exact grid evaluations and target
  highlights.
- Inflate recruitment per arm by ceiling(n / (1 - dropout)). Show recruitment
  separately from the analyzable sample. This is an expected-loss calculation.
- Save and revise named session-local scenarios, compare them and export CSV
  with assumptions, inputs and results.
- On explicit request, simulate the pooled t statistic from independent
  Gaussian sufficient statistics. Show seeded rejection frequencies, Monte
  Carlo standard errors, Wilson intervals and measured runtime.

Keep the app deployable on Streamlit Community Cloud under Python 3.12.
Use no accounts, external data or persistent database in the application.
Unequal allocation, paired and Welch tests are outside this release.

## Verification

Preserve baseline tests and exercise the planning features with pytest and
Streamlit AppTest. Cross-check ordinary inputs with statsmodels and extreme
tails using the conditional normal/chi-square representation. Verify a clean
install, a local launch and the public URL once deployed.

The original proposal and checkpoint remain available in Git history and
CHECKPOINT.md.
