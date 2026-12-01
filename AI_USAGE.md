# Agentic coding log

## Final-project session

Kaixi Chong supplied the target repository, course materials and requirements
for the planning workflow. OpenAI Codex used the desktop coding agent, shell,
Git and official documentation to inspect, edit and verify the repository.
This log covers the final-project handoff session. The checkpoint describes
earlier work, for which this session has no firsthand agent transcript.

1. Codex read the assignment and feedback, cloned the existing public
   repository, and identified the noncentral-t engine and Streamlit tests to
   preserve. GitHub write access requires the owner's authentication.
2. The Windows Python command initially resolved to a Microsoft Store alias,
   so it could not read the HTML or install dependencies. Codex extracted
   the assignment text with PowerShell and used Codex's bundled Python 3.12
   to bootstrap an isolated virtual environment.

3. Codex retained the pooled t engine and added planning functions, with
   an explicit exception type to distinguish infeasible designs from
   numerical failures. The app shows integer sample-size points, evaluates
   power on a grid, and uses session state for editable scenarios. A
   sufficient-statistic simulator makes the memory footprint independent of
   participants per arm. Implementation commit: `f76fd43`.
4. A first UI pass nested an expander inside another expander. AppTest
   caught the Streamlit exception. Codex replaced it with a checkbox.
   Later, Edge showed that saving caused the scenario panel to close,
   hiding the export button. Codex moved the section to a bordered
   container and verified an actual CSV download. An audit identified
   advisories in the baseline Streamlit and Pillow versions. Codex
   updated dependencies, adjusted the chart assertions for the current
   Streamlit API, and reran tests and the audit. Kaixi authorized MIT
   licensing in the chat.
5. Codex checked integer minimality at 80% and 90% power, compared 72
   cases with statsmodels, checked two extreme probabilities using
   conditional normal integration, and exercised the simulation and
   scenario workflow. Commands and measured results are in
   [VERIFICATION.md](VERIFICATION.md).

The checkpoint source documents earlier reported work. This session did
not establish which agent or model was used before the handoff. The
final-project tool was OpenAI Codex on desktop. The session did not expose
an exact model identifier to record. The tests and browser checks above
are agent-run evidence. Kaixi can add any personal verification and earlier
work they can substantiate after reproducing the demo.

A useful pattern from this session was to preserve the original calculation
entry points and verify the new planning layer independently. The later
browser check caught a workflow problem that was invisible to the server
side AppTest. A short user walkthrough and a numerical reference check
answer different questions about whether an app is ready.

## Publication

Kaixi completed the Git Credential Manager authorization in Chrome.
Codex pushed the existing main branch without rewriting history, verified
the GitHub Actions result and deployed app.py from main in Kaixi's
Streamlit Community Cloud workspace. Codex tested the public application
in a separate browser session before adding the URL to the README.

## December 1 final acceptance session

Kaixi requested a fresh-clone, numerical, browser and publication check
before recording. Codex left the calculation and interface source intact.
Codex ran the full suite on a fresh clone, repeated the numerical comparisons,
and drove the local and public interfaces in independent browser contexts.
A first setup attempt started two pip installs in one environment and hit
a Windows file lock. The acceptance run used a new clone and installed
runtime and test dependencies sequentially. Codex also checked a complete
anonymous Streamlit navigation after an intermediate auth URL appeared.
Results and tested revision are recorded in [VERIFICATION.md](VERIFICATION.md).
