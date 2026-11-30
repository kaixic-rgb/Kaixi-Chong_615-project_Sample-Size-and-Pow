import altair as alt
import streamlit as st

from design import dropout_fraction, recruitment_size
from explorer_views import design_exploration, monte_carlo, scenarios
from power_calc import MAX_N, PowerError, calculate_power, check_alpha, effect_from_means, find_sample_size, power_curve

cached_power_curve = st.cache_data(max_entries=64, show_spinner=False)(power_curve)


def format_probability(value):
    if value == 0:
        return "0"
    if value == 1:
        return "1"
    if value < 0.000001 or 1 - value < 0.000001:
        return f"{value:.12g}"
    return f"{value:.6f}"


def make_chart(points, selected_n, selected_power, target=None):
    source = alt.Data(values=points)
    x = alt.X("n:Q", title="Participants per group", scale=alt.Scale(zero=False))
    y = alt.Y("power:Q", title="Statistical power", scale=alt.Scale(domain=[0, 1]))
    line = (
        alt.Chart(source)
        .mark_line(color="#2374b4", strokeWidth=3)
        .encode(x=x, y=y, tooltip=[alt.Tooltip("n:Q", title="n per group"), alt.Tooltip("power:Q", format=".6f")])
    )
    dot = (
        alt.Chart(alt.Data(values=[{"n": selected_n, "power": selected_power}]))
        .mark_point(filled=True, size=145, color="#e0722c")
        .encode(x=x, y=y, tooltip=[alt.Tooltip("n:Q", title="Selected n"), alt.Tooltip("power:Q", format=".8f")])
    )
    vertical = (
        alt.Chart(alt.Data(values=[{"n": selected_n}]))
        .mark_rule(color="#e0722c", strokeDash=[4, 4], opacity=0.65)
        .encode(x="n:Q")
    )
    layers = [line, vertical, dot]
    if target is not None:
        target_line = (
            alt.Chart(alt.Data(values=[{"target": target}]))
            .mark_rule(color="#388c60", strokeDash=[7, 4], strokeWidth=2)
            .encode(y="target:Q", tooltip=[alt.Tooltip("target:Q", title="Target power", format=".6f")])
        )
        layers.append(target_line)
    return alt.layer(*layers).properties(height=370).interactive()


def make_sensitivity_chart(points, effect, selected_power, target, show_selected):
    source = alt.Data(values=points)
    x = alt.X("effect:Q", title="Assumed Cohen's d", scale=alt.Scale(zero=True))
    y = alt.Y("power:Q", title="Statistical power", scale=alt.Scale(domain=[0, 1]))
    line = (
        alt.Chart(source)
        .mark_line(color="#6b58a0", strokeWidth=3)
        .encode(x=x, y=y, tooltip=[alt.Tooltip("effect:Q", format=".3f"),
                                   alt.Tooltip("power:Q", format=".6f")])
    )
    dot = (
        alt.Chart(alt.Data(values=[{"effect": effect, "power": selected_power}]))
        .mark_point(color="#e0722c", filled=True, size=140)
        .encode(x=x, y=y)
    )
    target_line = (
        alt.Chart(alt.Data(values=[{"target": target}]))
        .mark_rule(color="#388c60", strokeDash=[7, 4], strokeWidth=2)
        .encode(y="target:Q")
    )
    layers = [line, target_line]
    if show_selected:
        layers.append(dot)
    return alt.layer(*layers).properties(height=290)


def main():
    st.set_page_config(page_title="Study Design Explorer", layout="wide")
    st.title("Interactive Sample Size, Power, and Study Design Explorer")
    st.write(
        "Plan a study with two independent groups and a continuous outcome. "
        "Calculations use a two-sided, equal-variance t-test with equal group sizes."
    )

    mode = st.radio("What would you like to calculate?", ["Calculate Sample Size", "Calculate Power"])
    input_mode = st.radio("How do you want to enter the effect?", ["Mean Difference + SD", "Cohen's d"], horizontal=True)

    if input_mode == "Mean Difference + SD":
        c1, c2 = st.columns(2)
        with c1:
            diff = st.number_input("Expected mean difference", value=0.5, format="%.10g")
        with c2:
            sd = st.number_input("Common standard deviation", value=1.0, format="%.10g")
    else:
        effect = st.number_input("Cohen's d", value=0.5, format="%.10g")

    alpha = st.number_input("Significance level (alpha)", value=0.05, format="%.10g")
    target = st.number_input("Target power", value=0.80, format="%.10g",
                             help="Used as a planning benchmark in fixed sample-size mode.")
    fixed_n = None
    if mode == "Calculate Power":
        fixed_n = st.number_input("Participants per group", min_value=2, max_value=MAX_N, value=64, step=1)
    dropout = dropout_fraction(st.number_input("Expected dropout (%)", 0.0, 95.0, 0.0, 0.5))

    try:
        d = effect_from_means(diff, sd) if input_mode == "Mean Difference + SD" else abs(effect)
        alpha = check_alpha(alpha)
        if not alpha < target < 1:
            raise PowerError("Target power must be greater than alpha and less than 1.")
        if fixed_n is None:
            n, power = find_sample_size(d, alpha, target)
        else:
            n = fixed_n
            power = calculate_power(n, d, alpha)
        recruits = recruitment_size(n, dropout)
    except (PowerError, OverflowError, ValueError) as exc:
        st.error(str(exc))
        return

    st.divider()
    st.subheader("Results")
    a, b, c = st.columns(3)
    a.metric("Analyzable per arm", f"{n:,}")
    b.metric("Analyzable total", f"{2 * n:,}")
    c.metric("Power", format_probability(power))

    beta = 1 - power
    if beta == 0:
        st.write("Type II error probability (beta): approximately 0 at floating-point precision")
    else:
        st.write(f"Type II error probability (beta): {format_probability(beta)}")
    if mode == "Calculate Sample Size":
        st.success(f"The smallest sample size meeting target power {target:g} is {n:,} per group.")
        st.write(f"Achieved power at this integer sample size: **{format_probability(power)}**")
    else:
        st.write(f"With {n:,} participants in each group, the estimated power is **{format_probability(power)}**.")

    a, b = st.columns(2)
    a.metric("Recruit per arm", f"{recruits:,}")
    b.metric("Recruit total", f"{2 * recruits:,}")
    st.caption(
        "Recruitment is inflated for expected losses. This rule cannot guarantee retention "
        "and does not model informative missingness."
    )

    valid_target = alpha < target < 1
    with st.expander("Power vs. Sample Size"):
        try:
            points = cached_power_curve(n, d, alpha)
            st.altair_chart(make_chart(points, n, power, target if valid_target else None), use_container_width=True)
            st.caption("Hover for values. Drag to pan, scroll to zoom, and double-click to reset.")
        except PowerError as exc:
            st.warning(str(exc))

    if valid_target:
        design_exploration(n, d, alpha, target, power, make_sensitivity_chart)
    else:
        st.warning("To explore target-based designs, set target power above alpha and below 1.")
    scenarios(d, alpha, target, dropout, fixed_n)
    monte_carlo(n, d, alpha)

    with st.expander("Assumptions and limitations"):
        st.markdown(
            """
            - Independent normal observations and two separate groups.
            - Continuous outcomes and a common within-group standard deviation.
            - Two-sided pooled-variance t-test with 1:1 allocation.
            - Sample size is **per group**; total sample size is twice that number.
            - Power uses the noncentral t distribution under the entered effect size.
            - This calculator does not support unequal group sizes, Welch's test, or paired designs.
            """
        )


if __name__ == "__main__":
    main()
