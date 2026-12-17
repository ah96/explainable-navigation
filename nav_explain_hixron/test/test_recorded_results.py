"""The numbers the publications report, recomputed from the recorded files."""

import csv
import re

import pytest

from nav_explain_hixron.results import LEVELS, MACHINES, aggregate, mean_runtimes, results_folder
from nav_explain_hixron.scenarios import data_root


def test_every_machine_has_a_file_per_extroversion_level():
    for machine in MACHINES:
        assert len(aggregate(machine)) == len(LEVELS) == 11


def test_the_reported_runtimes_are_the_means_of_the_laptop_run():
    visual, textual = mean_runtimes(aggregate("laptop"))
    assert round(visual, 2) == 348.90
    assert round(visual + textual, 2) == 349.24
    assert textual == pytest.approx(0.34, abs=0.01)


def test_cells_of_the_aggregation_follow_from_the_recorded_rows():
    with open(results_folder("laptop") / "10.csv", newline="") as fh:
        recorded = list(csv.DictReader(fh))
    row = aggregate("laptop")[-1]
    assert row["visual_N"] == float(recorded[-1]["visual_N"]) == 177
    assert row["textual_N"] == 141
    assert row["N_objects"] == pytest.approx(sum(float(r["N_objects"]) for r in recorded) / 177)


def test_more_extroverted_robots_explained_more_often_in_the_recorded_run():
    visual = [r["visual_N"] for r in aggregate("laptop")]
    assert visual == sorted(visual)


def test_only_the_totally_introverted_robot_missed_a_deviation_in_the_recorded_run():
    assert [r["N_deviations"] for r in aggregate("laptop")] == [1] + [2] * 10


def test_every_action_of_a_recorded_plan_is_an_action_of_the_planning_domain():
    planning = data_root() / "icra2024" / "planning"
    domain = (planning / "domain_icra.pddl").read_text()
    actions = set(re.findall(r"\(:durative-action\s+(\S+)", domain))
    plans = sorted(planning.glob("*.dot"))
    assert len(plans) == 4 and len(actions) >= 12
    for plan in plans:
        used = set(re.findall(r'label="(\w+)_(?:start|end)\n', plan.read_text()))
        assert used and used <= actions, (plan.name, used - actions)
        kind, personality = plan.stem.split("_")[1], plan.stem.split("_")[0]
        assert f"explain_{kind}_{personality}" in used
