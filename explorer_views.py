"""Streamlit views for exploring and recording study designs."""

from time import perf_counter

import altair as alt
import streamlit as st

from design import (
    dropout_fraction, heatmap, recruitment_size, scenario_csv, scenario_result,
    sensitivity, simulate,
)
from power_calc import MAX_N, PowerError

cached_sensitivity = st.cache_data(max_entries=64, show_spinner=False)(sensitivity)
cached_heatmap = st.cache_data(max_entries=32, show_spinner=False)(heatmap)


def design_exploration(n, d, alpha, target, power, sensitivity_chart):
    with st.expander("Effect-size sensitivity and power heatmap", expanded=True):
        st.caption("Vary Cohen's d at the selected analyzable n, or compare the minimum n at the same target.")
        left, right = st.columns(2)
        low = left.number_input("Minimum Cohen's d", 0.0, 10.0, 0.0, 0.05)
        high = right.number_input("Maximum Cohen's d", 0.0, 10.0, min(10.0, max(0.8, 1.6 * d)), 0.05)
        try:
            rows = cached_sensitivity(n, d, alpha, target, low, high)
        except PowerError as exc:
            st.warning(str(exc))
            return

        cols = st.columns(2)
        with cols[0]:
            st.altair_chart(
                sensitivity_chart(rows, d, power, target, low <= d <= high),
                use_container_width=True,
            )
        with cols[1]:
            chart = (
                alt.Chart(alt.Data(values=[row for row in rows if row["required"] is not None]))
                .mark_point(filled=True, color="#2374b4", size=45)
                .encode(
                    x=alt.X("effect:Q", title="Assumed Cohen's d", scale=alt.Scale(domain=[low, high])),
                    y=alt.Y("required:Q", title="Minimum analyzable n per arm", scale=alt.Scale(zero=False),
                            axis=alt.Axis(tickMinStep=1)),
                    tooltip=[alt.Tooltip("effect:Q", format=".5g"), alt.Tooltip("required:Q", format=",d")],
                )
            )
            if low <= d <= high:
                selected = alt.Chart(alt.Data(values=[{"effect": d}])).mark_rule(
                    color="#e0722c", strokeDash=[4, 4]
                ).encode(x="effect:Q")
                chart = chart + selected
            st.altair_chart(chart.properties(height=290), use_container_width=True)
        unavailable = sum(row["required"] is None for row in rows)
        st.caption(
            f"Dashed horizontal line marks target power ({target:.1%}). Orange marks selected d when "
            f"it falls in range. {unavailable} of {len(rows)} sampled effects have no solution within "
            f"{MAX_N:,} analyzable participants per arm."
        )
        if st.checkbox("Show sensitivity values"):
            st.dataframe(rows, hide_index=True, use_container_width=True, column_config={
                "effect": "Cohen d", "power": "Power at selected n",
                "required": st.column_config.NumberColumn("Minimum n per arm", format="%d"),
                "status": "Target status",
            })

        if not st.checkbox("Show power heatmap", value=True):
            return
        left, middle, right = st.columns(3)
        low_n = left.number_input("Heatmap minimum n per arm", 2, MAX_N, 2)
        high_n = middle.number_input("Heatmap maximum n per arm", 2, MAX_N, min(MAX_N, max(30, 2 * n)))
        size = right.selectbox("Grid resolution", [12, 20, 30], format_func=lambda v: f"{v} × {v} max")
        try:
            cells = cached_heatmap(alpha, target, low, high, low_n, high_n, size)
        except PowerError as exc:
            st.warning(str(exc))
            return
        x = alt.X("effect:O", title="Cohen's d (grid points)", sort="ascending",
                  axis=alt.Axis(labelAngle=-45, format=".3g"))
        y = alt.Y("n:O", title="Analyzable n per arm (grid points)", sort="descending",
                  axis=alt.Axis(format=",d"))
        base = alt.Chart(alt.Data(values=cells)).encode(x=x, y=y)
        tiles = base.mark_rect().encode(
            color=alt.Color("power:Q", title="Power", scale=alt.Scale(domain=[0, 1], scheme="viridis"),
                            legend=alt.Legend(format=".0%")),
            tooltip=[alt.Tooltip("effect:Q", title="Cohen d", format=".5g"),
                     alt.Tooltip("n:Q", title="Analyzable n per arm", format=",d"),
                     alt.Tooltip("power:Q", title="Power", format=".4%"),
                     alt.Tooltip("meets:N", title="Meets target")],
        )
        marks = base.transform_filter("datum.meets").mark_point(
            shape="circle", size=18, filled=True, color="#111827", stroke="white", strokeWidth=0.75,
        )
        st.altair_chart((tiles + marks).properties(height=360), use_container_width=True)
        st.caption(f"Each tile is one evaluated design. Dots identify designs meeting the {target:.1%} target.")


def scenarios(d, alpha, target, dropout, fixed_n):
    with st.expander("Scenario comparison", expanded=True):
        st.caption("Save separate plans in this browser session and export them before closing or reloading.")
        rows = st.session_state.setdefault("study_scenarios", [])
        choices = ["New scenario"] + [f"{i + 1}. {row['Scenario']}" for i, row in enumerate(rows)]
        revision = st.session_state.get("scenario_revision", 0)
        selection = st.selectbox("Scenario to edit", choices, key=f"scenario_choice_{revision}")
        index = choices.index(selection) - 1
        existing = rows[index] if index >= 0 else None
        preset = "Use current design"
        if existing is None:
            preset = st.selectbox("Starting assumptions", [preset, "Conservative", "Expected", "Optimistic"])
        preset_effect = {"Conservative": 0.8 * d, "Expected": d, "Optimistic": min(1.2 * d, 1.7976931348623157e308)}
        suggested_name = preset if preset in preset_effect else ""
        defaults = existing or {
            "Scenario": suggested_name, "Cohen d": preset_effect.get(preset, d),
            "Alpha": alpha, "Target power": target, "Dropout fraction": dropout,
            "Mode": "Minimum n" if fixed_n is None else "Fixed n",
            "Analyzable per arm": fixed_n or 64,
        }
        with st.form(f"scenario_{revision}_{index}_{preset}"):
            name = st.text_input("Scenario name", defaults["Scenario"], max_chars=80)
            a, b, c = st.columns(3)
            effect = a.number_input("Scenario Cohen's d", value=defaults["Cohen d"], format="%.10g")
            level = b.number_input("Scenario alpha", value=defaults["Alpha"], format="%.10g")
            goal = c.number_input("Scenario target power", value=defaults["Target power"], format="%.10g")
            a, b, c = st.columns(3)
            loss = a.number_input("Scenario dropout (%)", 0.0, 95.0, round(defaults["Dropout fraction"] * 100, 12), 0.5)
            strategy = b.selectbox("Scenario calculation", ["Minimum n", "Fixed n"], index=int(defaults["Mode"] == "Fixed n"))
            n = c.number_input("Scenario n per arm (fixed mode)", 2, MAX_N, defaults["Analyzable per arm"])
            save = st.form_submit_button("Update scenario" if existing else "Add scenario")
        delete = st.button("Delete selected scenario", disabled=existing is None)
        reset = st.button("Reset scenarios", disabled=not rows)
        try:
            if save:
                if existing is None and len(rows) >= 15:
                    raise PowerError("Save up to 15 scenarios per session.")
                row = scenario_result(name, effect, level, goal, dropout_fraction(loss),
                                      n if strategy == "Fixed n" else None)
                if existing is None:
                    rows.append(row)
                else:
                    rows[index] = row
            if delete:
                rows.pop(index)
            if reset:
                rows.clear()
            if save or delete or reset:
                st.session_state["scenario_revision"] = revision + 1
                st.rerun()
        except PowerError as exc:
            st.error(str(exc))
        if rows:
            visible = [{k: v for k, v in row.items() if k not in {"Test", "Assumptions"}} for row in rows]
            st.dataframe(visible, hide_index=True, use_container_width=True)
            st.download_button("Download scenario CSV", scenario_csv(rows), "study-scenarios.csv", "text/csv")


def monte_carlo(n, d, alpha):
    with st.expander("Monte Carlo validation"):
        st.caption(
            "Simulate the exact pooled t statistic under independent normal sampling. "
            "Draw a standardized normal mean difference and an independent chi-square "
            "pooled variance, using bounded memory even for large n."
        )
        a, b, c = st.columns(3)
        reps = a.selectbox("Replications per check", [1000, 10000, 50000, 100000], index=1)
        seed = b.number_input("Random seed", 0, 2**32 - 1, 615)
        null = c.checkbox("Include null check", value=True)
        settings = (n, d, alpha, reps, seed, null)
        if st.button("Run simulation"):
            start = perf_counter()
            results = [("Entered effect", simulate(n, d, alpha, reps, seed))]
            if null:
                results.append(("Null (d = 0)", simulate(n, 0, alpha, reps, (seed + 1) % 2**32)))
            st.session_state["simulation"] = (settings, results, perf_counter() - start)
        last = st.session_state.get("simulation")
        if last and last[0] == settings:
            _, results, elapsed = last
            st.dataframe([
                {"Case": label, "Rejected": result["rejections"],
                 "Empirical": result["empirical"], "Theoretical": result["theoretical"],
                 "MC standard error": result["mcse"], "Wilson 95% lower": result["lower"],
                 "Wilson 95% upper": result["upper"]}
                for label, result in results
            ], hide_index=True, use_container_width=True)
            st.caption(
                f"{reps:,} replications per check · {elapsed:.3f} seconds · n = {n:,} per arm. "
                "The null check uses the next seed (wrapping at 2³²). Differences vary with Monte Carlo sampling."
            )
