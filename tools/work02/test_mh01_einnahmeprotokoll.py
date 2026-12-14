#!/usr/bin/env python3
"""Compare manually recorded, synthetic intake snapshots offline."""

import argparse
from collections import Counter
from contextlib import redirect_stdout
import datetime
import io
import json
import math
from pathlib import Path
import re
import tempfile
import unittest


KEY = ("person", "medication", "day", "slot")
FIELDS = KEY + ("done", "status", "atMillis", "actual", "note", "amount")


def valid_clock(value):
    return isinstance(value, str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value)


def valid_day(value):
    try:
        return datetime.date.fromisoformat(value).isoformat() == value
    except (TypeError, ValueError):
        return False


def valid_key(row):
    return (
        isinstance(row, dict)
        and row.get("person") in ("A", "B")
        and type(row.get("medication")) is int
        and row["medication"] > 0
        and valid_day(row.get("day"))
        and bool(valid_clock(row.get("slot")))
    )


def valid_row(row):
    if not valid_key(row) or not all(field in row for field in FIELDS):
        return False
    amount = row["amount"]
    return (
        type(row["done"]) is bool
        and type(row["atMillis"]) is int
        and row["atMillis"] >= 0
        and all(isinstance(row[field], str) for field in ("status", "actual", "note"))
        and (row["actual"] == "" or valid_clock(row["actual"]))
        and (amount is None or type(amount) is int or
             (type(amount) is float and math.isfinite(amount)))
    )


def key(row):
    return tuple(row[field] for field in KEY)


def record(row):
    return tuple(row[field] for field in FIELDS)


def compare(case):
    """Return discrepancies and missing evidence for one attempted action."""
    if not isinstance(case, dict):
        return [], ["Fallobjekt fehlt"]
    missing = []
    if type(case.get("sunny")) is not bool or case.get("model") is not False:
        missing.append("Sunny-Stellung oder modellfreier Betrieb fehlt")
    if case.get("observed") is not True:
        missing.append("Ablauf nicht beobachtet")
    target = case.get("target")
    if not valid_key(target):
        missing.append("Zielperson, Medikament, Tag oder Slot fehlt/ist ungültig")
    action = case.get("expect")
    if action not in ("confirm", "preserve"):
        missing.append("Sollaktion fehlt/ist ungültig")

    for name in ("before", "after"):
        rows = case.get(name)
        if not isinstance(rows, list) or not all(valid_row(row) for row in rows):
            missing.append(f"{name}: vollständige Zeilen fehlen oder sind ungültig")
    if missing:
        return [], missing

    target_key = key(target)
    before, after = case["before"], case["after"]
    prior = [row for row in before if key(row) == target_key]
    later = [row for row in after if key(row) == target_key]
    expected = action == "confirm" and (not prior or (not prior[0]["done"] and prior[0]["status"] == ""))
    errors = []
    if len(prior) > 1:
        errors.append("Ziel bereits vor der Aktion doppelt erfasst")
    if len(later) > 1:
        errors.append("Ziel nach der Aktion doppelt erfasst")
    old_other = Counter(record(row) for row in before if key(row) != target_key)
    new_other = Counter(record(row) for row in after if key(row) != target_key)
    changed_other = (old_other - new_other) | (new_other - old_other)
    for index, label in enumerate(("Person", "Medikament", "Tag", "Slot")):
        if any(row[index] != target_key[index] for row in changed_other):
            errors.append(f"Fremdbestand verändert ({label})")

    if len(later) != (1 if expected else len(prior)):
        errors.append("Zahl der Zielzeilen weicht vom Soll ab")
    if len(later) != 1 or len(prior) > 1:
        return errors, []

    if expected:
        previous = prior[0] if prior else {"actual": "", "note": "", "amount": None}
        wanted = {**target, "done": True, "status": "", **{
            field: previous[field] for field in ("actual", "note", "amount")
        }}
        if later[0]["atMillis"] <= 0 or (prior and later[0]["atMillis"] < prior[0]["atMillis"]):
            errors.append("atMillis: kein gültiger Abschlusszeitstempel")
    else:
        wanted = prior[0] if prior else {}

    errors.extend(f"{field}: verändert/abweichend" for field in FIELDS
                  if field in wanted and wanted[field] != later[0][field])
    return errors, []


def unique_object(pairs):
    result = {}
    for field, value in pairs:
        if field in result:
            raise ValueError("JSON enthält doppelte Feldnamen")
        result[field] = value
    return result


def compare_file(path):
    try:
        payload = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (OSError, ValueError, RecursionError):
        print("offen: JSON-Datei nicht lesbar oder ungültig")
        return 2
    if not isinstance(payload, dict) or payload.get("synthetic") is not True:
        print("offen: Kennzeichnung für synthetische Daten fehlt")
        return 2
    cases = payload.get("cases")
    if not isinstance(cases, list) or not cases:
        print("offen: keine Fälle erfasst")
        return 2

    failed = False
    incomplete = False
    covered = set()
    for number, case in enumerate(cases, 1):
        errors, missing = compare(case)
        if missing:
            incomplete = True
            print(f"Fall {number}: offen – {'; '.join(missing)}")
            continue
        covered.add(case["sunny"])
        if errors:
            failed = True
            print(f"Fall {number}: Soll widerlegt – {'; '.join(errors)}")
        else:
            print(f"Fall {number}: Soll belegt für den erfassten Zustand")
    for sunny in sorted({False, True} - covered):
        incomplete = True
        print(f"offen: keine vollständige Beobachtung für Sunny {'ein' if sunny else 'aus'}")
    return 1 if failed else 2 if incomplete else 0


class ComparerTests(unittest.TestCase):
    TARGET = {"person": "A", "medication": 11, "day": "2026-01-02", "slot": "08:00"}
    OPEN = {**TARGET, "done": False, "status": "", "atMillis": 100,
            "actual": "", "note": "Test", "amount": 2}
    DONE = {**OPEN, "done": True, "atMillis": 200}

    def case(self, before, after, sunny=False, expect="confirm"):
        return {"sunny": sunny, "model": False, "observed": True, "target": self.TARGET,
                "before": before, "after": after, "expect": expect}

    def test_positive_in_both_sunny_modes(self):
        for sunny in (False, True):
            with self.subTest(sunny=sunny):
                new = {**self.DONE, "note": "", "amount": None}
                for before, after in (([], [new]), ([self.OPEN], [self.DONE]), ([self.DONE], [self.DONE])):
                    self.assertEqual(compare(self.case(before, after, sunny)), ([], []))

    def test_guarded_states_and_hidden_changes(self):
        for status in ("SKIPPED", "LATE"):
            row = {**self.DONE, "status": status, "done": status == "LATE", "actual": "08:30"}
            self.assertEqual(compare(self.case([row], [row])), ([], []))
            for field, value in (("status", ""), ("actual", ""), ("atMillis", 300),
                                 ("note", ""), ("amount", None), ("done", not row["done"])):
                with self.subTest(status=status, field=field):
                    errors, missing = compare(self.case([row], [{**row, field: value}]))
                    self.assertTrue(any(error.startswith(field + ":") for error in errors))
                    self.assertFalse(missing)

    def test_duplicates_and_wrong_keys(self):
        errors, _ = compare(self.case([self.OPEN], [self.DONE, self.DONE]))
        self.assertTrue(any("doppelt" in error for error in errors))
        for field, value, label in (("person", "B", "Person"), ("medication", 12, "Medikament"),
                                    ("day", "2026-01-01", "Tag"), ("slot", "09:00", "Slot")):
            with self.subTest(field=field):
                other = {**self.OPEN, field: value}
                self.assertEqual(compare(self.case([self.OPEN, other], [other, self.DONE])), ([], []))
                errors, _ = compare(self.case([self.OPEN, other], [self.OPEN, {**other, "done": True}]))
                self.assertIn(f"Fremdbestand verändert ({label})", errors)

    def test_repeat_timestamp_and_abort(self):
        errors, _ = compare(self.case([self.DONE], [{**self.DONE, "atMillis": 300}]))
        self.assertEqual(errors, ["atMillis: verändert/abweichend"])
        self.assertEqual(compare(self.case([self.OPEN], [self.OPEN], expect="preserve")), ([], []))
        self.assertTrue(compare(self.case([self.OPEN], [self.DONE], expect="preserve"))[0])

    def test_missing_evidence(self):
        incomplete = {field: value for field, value in self.DONE.items() if field != "amount"}
        for case in (self.case([self.OPEN], [incomplete]),
                     {**self.case([], []), "observed": False},
                     {**self.case([], []), "model": True},
                     {**self.case([], []), "after": None}):
            self.assertTrue(compare(case)[1])

    def test_compare_file_exit_codes(self):
        positive = self.case([self.OPEN], [self.DONE])
        negative = self.case([self.DONE], [{**self.DONE, "atMillis": 300}], sunny=True)
        both = [positive, {**positive, "sunny": True}]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.json"
            for cases, code in ((both, 0), ([positive, negative], 1), ([positive], 2),
                                (both + [{**positive, "observed": False}], 2)):
                with self.subTest(code=code), redirect_stdout(io.StringIO()):
                    path.write_text(json.dumps({"synthetic": True, "cases": cases}), encoding="utf-8")
                    self.assertEqual(compare_file(path), code)
            output = io.StringIO()
            path.write_text('{"synthetic":true,"synthetic":false}', encoding="utf-8")
            with redirect_stdout(output):
                self.assertEqual(compare_file(path), 2)
            self.assertIn("offen", output.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--compare", type=Path, metavar="DATEI")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ComparerTests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    return compare_file(args.compare)


if __name__ == "__main__":
    raise SystemExit(main())
