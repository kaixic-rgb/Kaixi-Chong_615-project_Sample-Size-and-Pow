from pathlib import Path

from streamlit.testing.v1 import AppTest


APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_default_page():
    app = AppTest.from_file(APP).run(timeout=30)
    assert not app.exception
    assert app.metric[0].value == "64"
    assert app.metric[1].value == "128"
    assert app.get("arrow_vega_lite_chart")


def test_calculate_power_mode():
    app = AppTest.from_file(APP).run(timeout=30)
    app.radio[0].set_value("Calculate Power").run(timeout=30)
    assert not app.exception
    assert app.metric[0].value == "64"
    assert app.metric[1].value == "128"
    assert app.get("arrow_vega_lite_chart")


def test_cohens_d_mode():
    app = AppTest.from_file(APP).run(timeout=30)
    app.radio[1].set_value("Cohen's d").run(timeout=30)
    assert not app.exception
    assert app.metric[0].value == "64"


def test_bad_sd_shows_error_without_old_results():
    app = AppTest.from_file(APP).run(timeout=30)
    app.number_input[1].set_value(0.0).run(timeout=30)
    assert app.error
    assert not app.metric


def test_checkpoint_sensitivity_expander():
    app = AppTest.from_file(APP).run(timeout=30)
    assert not app.exception
    assert any("Effect-size sensitivity" in item.label for item in app.expander)


def widget(widgets, label):
    return next(item for item in widgets if item.label == label)


def test_dropout_and_chart_validation():
    app = AppTest.from_file(APP).run(timeout=30)
    widget(app.number_input, "Expected dropout (%)").set_value(10.0).run()
    assert widget(app.metric, "Recruit per arm").value == "72"
    assert len(app.get("arrow_vega_lite_chart")) == 4
    widget(app.number_input, "Minimum Cohen's d").set_value(0.9).run()
    assert app.warning and not app.exception
    assert widget(app.metric, "Analyzable per arm").value == "64"


def test_scenario_lifecycle_and_session_isolation():
    app = AppTest.from_file(APP).run(timeout=30)
    widget(app.selectbox, "Starting assumptions").set_value("Conservative").run()
    widget(app.button, "Add scenario").click().run()
    assert not app.exception and app.get("download_button")
    assert app.session_state["study_scenarios"][0]["Scenario"] == "Conservative"
    widget(app.selectbox, "Scenario to edit").set_value("1. Conservative").run()
    widget(app.text_input, "Scenario name").set_value("Revised")
    widget(app.number_input, "Scenario dropout (%)").set_value(10.0)
    widget(app.button, "Update scenario").click().run()
    assert app.session_state["study_scenarios"][0]["Scenario"] == "Revised"
    assert app.session_state["study_scenarios"][0]["Dropout fraction"] == 0.1
    other = AppTest.from_file(APP).run(timeout=30)
    assert not other.session_state["study_scenarios"]
    widget(app.selectbox, "Scenario to edit").set_value("1. Revised").run()
    widget(app.button, "Delete selected scenario").click().run()
    assert not app.session_state["study_scenarios"]
    widget(app.text_input, "Scenario name").set_value("New")
    widget(app.button, "Add scenario").click().run()
    widget(app.button, "Reset scenarios").click().run()
    assert not app.exception and not app.session_state["study_scenarios"]


def test_simulation_requires_click_and_hides_stale_results():
    app = AppTest.from_file(APP).run(timeout=30)
    assert not app.dataframe
    widget(app.button, "Run simulation").click().run()
    assert not app.exception
    result = app.dataframe[0].value
    assert list(result["Case"]) == ["Entered effect", "Null (d = 0)"]
    assert result["Theoretical"].iloc[1] == 0.05
    widget(app.number_input, "Random seed").set_value(7).run()
    assert not app.dataframe
