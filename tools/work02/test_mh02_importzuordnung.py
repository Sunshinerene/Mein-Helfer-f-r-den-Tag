#!/usr/bin/env python3
"""Offline comparison of synthetic Health Connect import observations."""

import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest


PROFILES = ("A", "B")


def row_counts(rows, candidates):
    if not isinstance(rows, list):
        raise ValueError("Momentaufnahme fehlt")
    counts = Counter()
    for row in rows:
        if (not isinstance(row, dict) or row.get("person") not in PROFILES
                or not isinstance(row.get("candidate"), str)
                or row["candidate"] not in candidates):
            raise ValueError("Zeile ohne eindeutigen Kandidaten oder Person")
        counts[row["candidate"], row["person"]] += 1
    return counts


def compare(case):
    """Return per-candidate observations, discrepancies and evidence gaps."""
    if not isinstance(case, dict):
        raise ValueError("Fallobjekt fehlt")
    target = case.get("target")
    action = case.get("action")
    if target not in PROFILES or action not in ("confirm", "abort", "retry"):
        raise ValueError("Sollprofil oder Aktion fehlt")
    candidates = case.get("candidates")
    if (not isinstance(candidates, list) or not candidates
            or not all(isinstance(c, str) and c for c in candidates)
            or len(set(candidates)) != len(candidates)):
        raise ValueError("Kandidaten fehlen oder sind mehrdeutig")
    selected = case.get("selected")
    if (not isinstance(selected, list)
            or not all(isinstance(c, str) and c in candidates for c in selected)
            or len(set(selected)) != len(selected)
            or (action != "abort" and not selected)):
        raise ValueError("Auswahl fehlt oder ist ungültig")

    before = row_counts(case.get("before"), candidates)
    after = row_counts(case.get("after"), candidates)
    if case.get("observed") is not True or case.get("final") is not True:
        raise ValueError("Aktion oder abschließender Bestand unbeobachtet")

    results = {}
    errors = []
    for candidate in candidates:
        initial = {person: before[candidate, person] for person in PROFILES}
        observed = {person: after[candidate, person] for person in PROFILES}
        wanted = initial.copy()
        should_import = action != "abort" and candidate in selected
        if should_import:
            wanted[target] = 1

        if should_import and initial[target] > 1:
            errors.append(f"{candidate}: Dublette bereits vorher im Sollprofil")
        if observed != wanted:
            errors.append(f"{candidate}: Bestand weicht vom Soll ab")
        if any(observed[p] > max(wanted[p], 1) for p in PROFILES):
            errors.append(f"{candidate}: zusätzliche Mehrfachzeilen")

        if observed != wanted or (should_import and initial[target] > 1):
            outcome = "abweichend"
        elif should_import and initial[target] == 0:
            outcome = "übernommen"
        elif should_import:
            outcome = "übersprungen"
        else:
            outcome = "unverändert"
        results[candidate] = (wanted, observed, outcome)

    added = sum(outcome == "übernommen" for _, _, outcome in results.values())
    reported = case.get("reported")
    gaps = []
    if reported == "none":
        if case.get("report_timing") != "none":
            gaps.append("Beobachtung der UI-Meldung unvollständig")
    elif type(reported) is int and reported >= 0:
        if reported != added:
            errors.append(f"UI meldet {reported}, korrekt neu übernommen: {added}")
        timing = case.get("report_timing")
        if timing == "before_commit":
            errors.append("Erfolg vor beobachtetem Schreibabschluss gemeldet")
        elif timing != "after_commit":
            gaps.append("Zeitfolge von Erfolgsmeldung und Schreibabschluss offen")
    else:
        gaps.append("UI-Meldung unbeobachtet")
    return results, errors, gaps


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Doppelte Feldnamen")
        result[key] = value
    return result


def compare_file(path):
    try:
        payload = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (OSError, ValueError, RecursionError):
        print("offen: JSON-Datei nicht lesbar oder ungültig")
        return 2
    if (not isinstance(payload, dict) or payload.get("synthetic") is not True
            or not isinstance(payload.get("cases"), list) or not payload["cases"]):
        print("offen: synthetische Fallliste fehlt")
        return 2

    failed = False
    incomplete = False
    for index, case in enumerate(payload["cases"], 1):
        try:
            results, errors, gaps = compare(case)
        except ValueError as error:
            incomplete = True
            print(f"Fall {index}: offen – {error}; unbekannt: Umfang nicht belastbar")
            continue
        totals = Counter()
        print(f"Fall {index}: Sollprofil {case['target']}")
        for candidate, (wanted, observed, outcome) in results.items():
            totals[outcome] += 1
            print(f"  {candidate!r}: Soll {wanted}, Ist {observed}, {outcome}")
        unknown = "UI-Evidenz offen" if gaps else "0"
        print(f"  korrekt übernommen: {totals['übernommen']}, "
              f"übersprungen: {totals['übersprungen']}, "
              f"unverändert: {totals['unverändert']}, abweichend: {totals['abweichend']}, "
              f"unbekannt: {unknown}")
        for error in errors:
            print(f"  Soll widerlegt: {error}")
        for gap in gaps:
            print(f"  offen: {gap}")
        if not errors and not gaps:
            print("  Soll belegt für die erfasste Beobachtung")
        failed |= bool(errors)
        incomplete |= bool(gaps)
    return 1 if failed else 2 if incomplete else 0


class ComparisonTests(unittest.TestCase):
    # Testquelle und Zeitpunkt dürfen profilübergreifend gleich sein. Die
    # synthetischen Messwerte hinter a1/a2 und b1 sind unterscheidbar.
    B1 = {"candidate": "b1", "person": "B"}

    def case(self, people=("A", "A"), **changes):
        rows = [{"candidate": c, "person": p} for c, p in zip(("a1", "a2"), people)]
        return {"target": "A", "action": "confirm", "candidates": ["a1", "a2", "b1"],
                "selected": ["a1", "a2"], "before": [self.B1], "after": [self.B1, *rows],
                "observed": True, "final": True, "reported": 2, "report_timing": "after_commit",
                **changes}

    def test_complete_both_profiles(self):
        for target in PROFILES:
            with self.subTest(target=target):
                results, errors, gaps = compare(self.case((target, target), target=target))
                self.assertFalse(errors or gaps)
                self.assertEqual([r[2] for r in results.values()],
                                 ["übernommen", "übernommen", "unverändert"])

    def test_switch_before_first_and_between_rows(self):
        for people in (("B", "B"), ("A", "B")):
            with self.subTest(people=people):
                results, errors, gaps = compare(self.case(people))
                self.assertTrue(errors)
                self.assertFalse(gaps)
                self.assertEqual(results["a2"][1], {"A": 0, "B": 1})

    def test_partial_and_premature_full_success(self):
        _, errors, gaps = compare(self.case(("A",), report_timing="before_commit"))
        self.assertEqual(len(errors), 3)
        self.assertFalse(gaps)
        _, errors, gaps = compare(self.case(report_timing="before_commit"))
        self.assertEqual(len(errors), 1)
        self.assertFalse(gaps)

    def test_retry_duplicate_and_valid_skip(self):
        prior = self.case()["after"]
        case = self.case(action="retry", before=prior, after=prior, reported=0)
        results, errors, gaps = compare(case)
        self.assertFalse(errors or gaps)
        self.assertEqual(results["a1"][2], "übersprungen")
        _, errors, _ = compare({**case, "after": [*prior, prior[1]]})
        self.assertTrue(any("Mehrfachzeilen" in error for error in errors))

    def test_abort_differs_from_missing_evidence(self):
        case = self.case(action="abort", after=[self.B1], reported="none", report_timing="none")
        self.assertEqual(compare(case)[1:], ([], []))
        for changes in ({"after": None}, {"final": False}, {"observed": False},
                        {"after": [{"candidate": "a1"}]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                compare({**case, **changes})
        self.assertTrue(compare({**case, "reported": None})[2])

    def test_compare_file_exit_codes(self):
        from contextlib import redirect_stdout
        from io import StringIO

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.json"
            for case, code in ((self.case(), 0), (self.case(("A", "B")), 1),
                               (self.case(final=False), 2)):
                with self.subTest(code=code), redirect_stdout(StringIO()):
                    path.write_text(json.dumps({"synthetic": True, "cases": [case]}), encoding="utf-8")
                    self.assertEqual(compare_file(path), code)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--compare", type=Path, metavar="DATEI")
    args = parser.parse_args()
    if args.self_test:
        tests = unittest.defaultTestLoader.loadTestsFromTestCase(ComparisonTests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful() else 1
    return compare_file(args.compare)


if __name__ == "__main__":
    raise SystemExit(main())
