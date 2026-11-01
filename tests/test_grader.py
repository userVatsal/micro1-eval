"""Grader reliability tests: realistic response formats must not cause false
passes or false fails."""

import json

import pytest

from quanttrap.families import build_all
from quanttrap.grader import extract_answer, grade, to_number

TASKS = {t["id"]: t for t in build_all()}
NUM = next(t for t in TASKS.values() if t["family"] == "gilt_ai")   # negative number answer
PCT = next(t for t in TASKS.values() if t["family"] == "lev_etf")
DICT = next(t for t in TASKS.values() if t["family"] == "var_es")
SET = next(t for t in TASKS.values() if t["family"] == "bt_bias")


def r2(x):
    return round(x, 2)


# ---------------------------------------------------------------- no false fails
@pytest.mark.parametrize("fmt", [
    lambda a: json.dumps({"answer": a}),
    lambda a: f"Working...\n\n```json\n{json.dumps({'answer': a})}\n```",
    lambda a: f'Let me restate the format {{"answer": <number>}} first.\n...\n{{"answer": {a}}}',
    lambda a: json.dumps({"answer": str(a)}),
    lambda a: json.dumps({"answer": f"£{a:,.2f}"}),
    lambda a: f"**Final answer:** {a}",
    lambda a: json.dumps({"answer": f"−{abs(a)}" if a < 0 else str(a)}),
])
def test_correct_answer_in_many_formats_passes(fmt):
    a = r2(NUM["answer"])
    assert grade(NUM, fmt(a))["outcome"] == "pass"


def test_percent_sign_is_tolerated():
    a = r2(PCT["answer"])
    assert grade(PCT, json.dumps({"answer": f"{a}%"}))["outcome"] == "pass"


def test_rounding_to_requested_precision_passes_everywhere():
    for t in TASKS.values():
        if t["answer_type"] != "number":
            continue
        dp = 5 if t["family"] == "fx_fwd" else 4 if t["family"] == "am_put" else 3 if t["family"] == "sharpe_ac" else 2
        assert grade(t, json.dumps({"answer": round(t["answer"], dp)}))["outcome"] == "pass", t["id"]


def test_dict_keys_case_and_string_values():
    a = DICT["answer"]
    txt = json.dumps({"answer": {"VaR95": str(a["var95"]), "ES_95": f"{a['es95']:.2f}"}})
    assert grade(DICT, txt)["outcome"] == "pass"


def test_set_order_and_string_items():
    ans = list(reversed(SET["answer"]))
    assert grade(SET, json.dumps({"answer": [str(x) for x in ans]}))["outcome"] == "pass"


def test_last_json_object_wins():
    wrong, right = 999.0, r2(NUM["answer"])
    txt = f'First guess {{"answer": {wrong}}} ... on reflection:\n{{"answer": {right}}}'
    assert grade(NUM, txt)["outcome"] == "pass"


# ---------------------------------------------------------------- no false passes
def test_sign_error_fails():
    assert grade(NUM, json.dumps({"answer": -NUM["answer"]}))["outcome"] == "fail"


def test_just_outside_tolerance_fails():
    a = NUM["answer"] + 0.02
    assert grade(NUM, json.dumps({"answer": a}))["outcome"] == "fail"


def test_unit_scale_is_not_credited():
    g = grade(PCT, json.dumps({"answer": PCT["answer"] / 100}))
    assert g["outcome"] == "format_error" and "unit scale" in g["detail"]


def test_dict_one_key_wrong_fails():
    a = dict(DICT["answer"]); a["es95"] += 1
    assert grade(DICT, json.dumps({"answer": a}))["outcome"] == "fail"


def test_superset_and_subset_fail():
    full = SET["answer"]
    assert grade(SET, json.dumps({"answer": full + [3]}))["outcome"] == "fail"
    assert grade(SET, json.dumps({"answer": full[:-1]}))["outcome"] == "fail"
    assert grade(SET, json.dumps({"answer": []}))["outcome"] == "fail"


def test_hedged_multiple_answers_cannot_pass_by_luck():
    # A response listing several candidates: only the LAST JSON counts.
    wrong = NUM["traps"]["wrong_cum_ex_branch"]
    txt = f'{{"answer": {r2(NUM["answer"])}}} or maybe {{"answer": {r2(wrong)}}}'
    assert grade(NUM, txt)["outcome"] == "fail"


def test_no_answer_is_format_error():
    assert grade(NUM, "I am not sure.")["outcome"] == "format_error"
    assert grade(NUM, json.dumps({"result": 5}))["outcome"] == "format_error"


def test_to_number_edge_cases():
    assert to_number("(12.5)") == -12.5
    assert to_number("1,234.56") == 1234.56
    assert to_number("−3.2%") == -3.2
    assert to_number(True) is None
    assert extract_answer("") == (False, None)
