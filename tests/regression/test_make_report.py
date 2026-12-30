"""The committed reports show the numbers of the committed runs and data."""

import pytest
from make_report import OUT_DIR, REPORTS, latex, markdown


@pytest.mark.parametrize("name", REPORTS)
def test_the_reports_are_up_to_date(name):
    report = REPORTS[name]()
    for ending, written in (("tex", latex(name, report)), ("md", markdown(name, report))):
        committed = (OUT_DIR / name / f"{name}_report.{ending}").read_text()
        assert committed == written, "run python scripts/make_report.py"
