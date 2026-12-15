#!/usr/bin/env python3
"""Validate student_id.json against NTHU's student-ID rules PDF.

Requires pdfplumber: ``python -m pip install pdfplumber``.
Usage: ``python script/validate_student_id_rules.py student_id.json 816627133.pdf``.
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict

import pdfplumber


def normalize(value):
    value = unicodedata.normalize("NFKC", value)
    return re.sub(r"[\W_]+", "", value)


def pdf_codes(pdf):
    text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    return set(re.findall(r"(?<!\d)\d{4}(?!\d)", text))


def source_tracks(pdf, code):
    """Return track labels whose cells overlap a single-code PDF cell."""
    found = set()
    for page in pdf.pages:
        labels = []
        code_cells = []
        for table in page.find_tables():
            for row, values in zip(table.rows, table.extract(), strict=True):
                for value, box in zip(values, row.cells, strict=True):
                    if not value or not box:
                        continue
                    x0, top, x1, bottom = box
                    if (
                        280 <= x0
                        and x1 <= 410.5
                        and not re.fullmatch(r"\s*[-—]+\s*", value)
                        and not re.fullmatch(r"\s*\d+\s*", value)
                    ):
                        found_label = value.strip().replace("\n", "")
                        if "學年度" not in found_label:
                            labels.append((found_label, top, bottom))
                    if x0 >= 400 and re.search(
                        rf"(?<!\d){re.escape(code)}(?!\d)", value
                    ):
                        code_cells.append((value, (x0, top, x1, bottom)))
        for value, box in code_cells:
            codes_in_cell = re.findall(r"(?<!\d)\d{4}(?!\d)", value)
            if codes_in_cell != [code]:
                continue
            _, top, _, bottom = box
            for label, label_top, label_bottom in labels:
                if min(bottom, label_bottom) > max(top, label_top):
                    found.add(label)
    return found


def source_units_for_code(pdf, code, page_number):
    page = pdf.pages[page_number - 1]
    code_cells = []
    for table in page.find_tables():
        for row, values in zip(table.rows, table.extract(), strict=True):
            for value, box in zip(values, row.cells, strict=True):
                if (
                    value
                    and box
                    and box[0] >= 400
                    and re.search(rf"(?<!\d){re.escape(code)}(?!\d)", value)
                ):
                    if re.findall(r"(?<!\d)\d{4}(?!\d)", value) == [code]:
                        code_cells.append(box)
    if len(code_cells) != 1:
        return set()

    _, code_top, _, code_bottom = code_cells[0]
    units = set()
    for table in page.find_tables():
        for row, values in zip(table.rows, table.extract(), strict=True):
            if len(values) < 2 or len(row.cells) < 2:
                continue
            abbreviation, box = values[1], row.cells[1]
            if (
                abbreviation
                and box
                and min(code_bottom, box[3]) > max(code_top, box[1])
            ):
                units.add(abbreviation.strip().replace("\n", ""))
    return units


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_file", help="path to student_id.json")
    parser.add_argument("pdf_file", help="path to the source PDF")
    args = parser.parse_args()

    data = json.load(open(args.json_file, encoding="utf-8"))
    errors = []

    def check(name, condition, detail=""):
        status = "PASS" if condition else "FAIL"
        print(f"{status} {name}" + (f": {detail}" if detail else ""))
        if not condition:
            errors.append(name)

    with pdfplumber.open(args.pdf_file) as pdf:
        source_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        codes_in_pdf = pdf_codes(pdf)
        rules = data["code_rules"]
        codes_in_json = {rule["code"] for rule in rules}
        check(
            "PDF code inventory",
            codes_in_pdf == codes_in_json,
            f"PDF={len(codes_in_pdf)}, JSON={len(codes_in_json)}, missing={sorted(codes_in_pdf - codes_in_json)}, extra={sorted(codes_in_json - codes_in_pdf)}",
        )
        check(
            "record counts",
            len(rules) == 240 and len(codes_in_json) == 236,
            f"records={len(rules)}, unique={len(codes_in_json)}",
        )
        check(
            "PDF revision",
            data["source"]["revision_roc"] == "113.5.14" and "113.5.14" in source_text,
        )

        expected_segments = {
            "academic_year": {"start": 0, "end": 3},
            "college_code": {"start": 3, "end": 5},
            "department_digit": {"start": 5, "end": 6},
            "class_digit": {"start": 6, "end": 7},
            "serial": {"start": 7, "end": 9},
        }
        check(
            "nine-digit layout",
            data["encoding_rules"]["length"] == 9
            and data["encoding_rules"]["segments"] == expected_segments,
        )

        expected_classes = {
            "0": {"degree": "bachelor", "label": "單班"},
            "1": {"degree": "bachelor", "label": "清班或組別"},
            "2": {"degree": "bachelor", "label": "華班或組別"},
            "3": {"degree": "bachelor", "label": "梅班或組別"},
            "4": {
                "degree": "master",
                "admission_type": "overseas",
                "label": "碩班境外生（備用）",
            },
            "5": {
                "degree": "master",
                "admission_type": "regular",
                "label": "碩士一般學生",
            },
            "6": {
                "degree": "master",
                "admission_type": "regular",
                "label": "碩士一般學生",
            },
            "7": {
                "degree": "master",
                "admission_type": "early",
                "label": "碩士提前入學",
            },
            "8": {
                "degree": "phd",
                "admission_type": "regular",
                "label": "博士一般學生",
            },
            "9": {
                "degree": "phd",
                "admission_type": "direct_from_bachelor",
                "label": "學士逕讀博士",
            },
        }
        check(
            "class-digit defaults",
            data["encoding_rules"]["class_digit_defaults"] == expected_classes,
        )

        departments = {
            department["id"]: department for department in data["departments"]
        }
        colleges = {college["id"]: college for college in data["colleges"]}
        bad_references, bad_prefixes, bad_colleges = [], [], []
        for rule in rules:
            for department_id in rule["department_ids"]:
                department = departments.get(department_id)
                if not department:
                    bad_references.append((rule["code"], department_id))
                    continue
                prefixes = {
                    department["prefix_code"],
                    *department.get("alternate_prefix_codes", []),
                }
                if rule["code"][:3] not in prefixes:
                    bad_prefixes.append((rule["code"], department_id, sorted(prefixes)))
                college = colleges.get(department["college_id"])
                if not college or rule["code"][:2] not in college["codes"]:
                    bad_colleges.append((rule["code"], department_id))
        check("department references", not bad_references, str(bad_references[:5]))
        check("department prefix mappings", not bad_prefixes, str(bad_prefixes[:5]))
        check("college prefix mappings", not bad_colleges, str(bad_colleges[:5]))

        degree_mismatches = []
        for rule in rules:
            default_degree = expected_classes[rule["code"][-1]]["degree"]
            if rule["degree"] != default_degree and not (
                rule["code"] == "0064" and rule["degree"] == "bachelor"
            ):
                degree_mismatches.append((rule["code"], rule["degree"], default_degree))
        check(
            "degree/class-digit agreement",
            not degree_mismatches,
            str(degree_mismatches[:5]),
        )

        expected_serials = {
            "bachelor": [
                ("overseas_chinese", 61, 80),
                ("international", 81, 94),
                ("mainland_china", 95, 99),
            ],
            "master": [
                ("overseas_chinese", 1, 20),
                ("international", 21, 55),
                ("tigp", 56, 65),
                ("mainland_china", 66, 85),
                ("reserved", 86, 99),
            ],
            "phd": [
                ("tigp", 61, 70),
                ("mainland_china", 71, 80),
                ("overseas_chinese", 81, 85),
                ("reserved", 86, 90),
                ("international", 91, 99),
            ],
        }
        actual_serials = {
            degree: [(item["category"], item["min"], item["max"]) for item in items]
            for degree, items in data["encoding_rules"]["overseas_serial_rules"].items()
        }
        check("overseas serial ranges", actual_serials == expected_serials)
        check(
            "bachelor serial exception",
            data["encoding_rules"]["overseas_serial_rules"]["bachelor"][0].get(
                "exceptions"
            )
            == [{"department_ids": ["ieem", "chem"], "max": 69}],
        )

        historical_ok = True
        for code, through in (("0128", 107), ("0738", 108)):
            old_rules = [
                rule
                for rule in rules
                if rule["code"] == code and rule["effective_years"]["to"] == through
            ]
            historical_ok = (
                historical_ok
                and len(old_rules) == 1
                and old_rules[0]["status"] == "deprecated"
            )
        check("historical status for 0128/0738", historical_ok)
        expected_splits = sorted(
            [("0128", 1, 30), ("0128", 31, 50), ("0738", 1, 30), ("0738", 31, 99)]
        )
        actual_splits = sorted(
            (rule["code"], rule["serial_range"]["min"], rule["serial_range"]["max"])
            for rule in rules
            if rule["serial_range"]
        )
        check("track serial splits", actual_splits == expected_splits)

        bad_years, expired_active = [], []
        for rule in rules:
            years = rule["effective_years"]
            if years["to"] is not None and years["to"] < years["from"]:
                bad_years.append((rule["code"], years))
            if (
                years["to"] is not None
                and years["to"] < 113
                and rule["status"] != "deprecated"
            ):
                expired_active.append((rule["code"], years, rule["status"]))
        check("effective-year ranges", not bad_years, str(bad_years[:5]))
        check("expired rules deprecated", not expired_active, str(expired_active[:5]))

        for code, expected in {
            "0046": {"華語教學組", "印度研究組"},
            "0225": {"物理組", "應用物理組", "光電物理組"},
            "0230": {"化學組", "應用化學組"},
            "0340": {"工業工程組", "工程管理組"},
            "0710": {"財務金融組", "財務工程組"},
        }.items():
            source = {normalize(label) for label in source_tracks(pdf, code)}
            records = [rule for rule in rules if rule["code"] == code]
            actual = {normalize(label) for rule in records for label in rule["tracks"]}
            wanted = {normalize(label) for label in expected}
            check(
                f"PDF tracks for {code}",
                source == wanted and actual == wanted,
                f"PDF={sorted(source)}, JSON={sorted(actual)}",
            )

        expected_ls_units = {"LSIP", "LSBS", "LSBT", "LSMC", "LSMM", "LSSN", "LS"}
        source_ls_units = source_units_for_code(pdf, "0808", 4)
        code_0808 = next((rule for rule in rules if rule["code"] == "0808"), None)
        mapped_ls_units = (
            {departments[item]["abbr"] for item in code_0808["department_ids"]}
            if code_0808
            else set()
        )
        check(
            "LSCO 0808 shared units",
            source_ls_units == expected_ls_units
            and mapped_ls_units == expected_ls_units,
            f"PDF={sorted(source_ls_units)}, JSON={sorted(mapped_ls_units)}",
        )
        check(
            "LS prefix exception",
            "080" in departments["ls"].get("alternate_prefix_codes", []),
        )

        by_code = defaultdict(list)
        for rule in rules:
            by_code[rule["code"]].append(rule)
        keln_ok = (
            departments.get("keln", {}).get("prefix_code") == "092"
            and "093"
            not in departments.get("keln", {}).get("alternate_prefix_codes", [])
            and departments.get("keln_admin", {}).get("prefix_code") == "093"
            and by_code["0925"][0]["department_ids"] == ["keln"]
            and by_code["0925"][0]["tracks"] == []
            and by_code["0926"][0]["department_ids"] == ["keln"]
            and by_code["0926"][0]["tracks"] == ["金門專班"]
            and by_code["0935"][0]["department_ids"] == ["keln_admin"]
            and by_code["0935"][0]["tracks"] == []
        )
        check("KELN program mappings", keln_ok)
        keln_source_cells = []
        for table in pdf.pages[4].find_tables():
            for row, values in zip(table.rows, table.extract(), strict=True):
                for value, box in zip(values, row.cells, strict=True):
                    if value and box and 180 <= box[0] < 410:
                        keln_source_cells.append(normalize(value))
        for name in (
            "教育與學習科技學系課程與教學碩士在職專班",
            "教育與學習科技學系教育行政碩士在職專班",
        ):
            check(
                f"PDF KELN program name: {name}",
                any(normalize(name) in cell for cell in keln_source_cells),
            )
        check(
            "KPCN alternate prefix",
            "098" in departments["kpcn"].get("alternate_prefix_codes", []),
        )
        check(
            "CSR alternate prefix",
            "502" in departments["csr"].get("alternate_prefix_codes", []),
        )

    print(f"RESULT {'PASS' if not errors else 'FAIL'} ({len(errors)} failed checks)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
