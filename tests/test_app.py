"""Automatic checks for PharmaStock AI.  Run:  python -m pytest -q"""
from datetime import date
import sys, pathlib

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import app  # noqa: E402

TODAY = date(2026, 11, 6)


def make(rows):
    return pd.DataFrame(rows, columns=app.REQUIRED_COLUMNS)


def test_sample_data_has_required_columns():
    df = app.sample_data(TODAY)
    assert all(c in df.columns for c in app.REQUIRED_COLUMNS)


def test_status_rules():
    df = make([
        ["A", "1", 50, 10, "2026-11-01", 1, 2],   # expired
        ["B", "2", 50, 10, "2026-12-05", 1, 2],   # 29 days -> near
        ["C", "3", 50, 10, "2026-12-06", 1, 2],   # 30 days -> NOT near
        ["D", "4", 10, 10, "2027-06-01", 1, 2],   # qty == reorder -> low
        ["E", "5", 99, 10, "2027-06-01", 1, 2],   # ok
    ])
    clean, msgs = app.validate_stock(df)
    out = app.add_status(clean, TODAY)
    assert list(out["Status"]) == ["Expired", "Near Expiry", "OK", "Low Stock", "OK"]
    assert msgs == []


def test_missing_column_is_reported():
    df = make([["A", "1", 5, 1, "2027-01-01", 1, 2]]).drop(columns=["Cost_Price"])
    clean, msgs = app.validate_stock(df)
    assert clean.empty and "Cost_Price" in msgs[0]


def test_bad_rows_skipped_not_guessed():
    df = make([
        ["A", "1", "abc", 1, "2027-01-01", 1, 2],
        ["B", "2", -5, 1, "2027-01-01", 1, 2],
        ["C", "3", 5, 1, "not a date", 1, 2],
        ["", "4", 5, 1, "2027-01-01", 1, 2],
        ["Good", "5", 5, 1, "2027-01-01", 1, 2],
    ])
    clean, msgs = app.validate_stock(df)
    assert list(clean["Medicine_Name"]) == ["Good"]
    assert "4 row(s) skipped" in msgs[0]


def test_metrics_and_reorder():
    df = app.add_status(app.validate_stock(make([
        ["A", "1", 4, 10, "2027-06-01", 100, 120],   # low -> order 16
        ["B", "2", 3, 10, "2026-01-01", 50, 60],      # expired + low -> not reordered
    ]))[0], TODAY)
    m = app.summary_metrics(df)
    assert m["value_cost"] == 550 and m["expired_loss"] == 150
    ro = app.reorder_list(df)
    assert list(ro["Medicine_Name"]) == ["A"]
    assert ro.loc[0, "Suggested_Order_Qty"] == 16


def test_search_and_filter():
    df = app.add_status(app.validate_stock(app.sample_data(TODAY))[0], TODAY)
    assert len(app.filter_stock(df, search="panadol")) == 1
    assert set(app.filter_stock(df, categories=["Diabetes"])["Category"]) == {"Diabetes"}
    assert len(app.filter_stock(df, search="(.*")) == 0   # regex-like text is safe


def test_password_hash_roundtrip():
    h = app.hash_password("Correct-Horse-9")
    assert app.verify_password("Correct-Horse-9", h)
    assert not app.verify_password("wrong", h)
    assert not app.verify_password("x", "garbage")
    assert "Correct-Horse-9" not in h


def test_csv_formula_injection_blocked():
    df = pd.DataFrame({"Medicine_Name": ["=HYPERLINK(\"http://evil\")", "+1", "Panadol"]})
    out = app.make_csv_safe(df)
    assert out["Medicine_Name"].tolist() == ["'=HYPERLINK(\"http://evil\")", "'+1", "Panadol"]
