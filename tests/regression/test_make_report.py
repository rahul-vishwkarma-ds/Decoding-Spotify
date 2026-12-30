"""The committed reports show the numbers of the committed runs and data."""

import make_report
import pytest
from make_report import OUT_DIR, REPORTS, latex, markdown


@pytest.mark.parametrize("name", REPORTS)
def test_the_reports_are_up_to_date(name):
    report = REPORTS[name]()
    for ending, written in (("tex", latex(name, report)), ("md", markdown(name, report))):
        committed = (OUT_DIR / name / f"{name}_report.{ending}").read_text()
        assert committed == written, "run python scripts/make_report.py"


def test_without_pdflatex_both_reports_are_written_as_text(tmp_path, monkeypatch):
    monkeypatch.setattr(make_report, "OUT_DIR", tmp_path)
    monkeypatch.setenv("PATH", "")
    with pytest.raises(SystemExit, match="pdflatex not found"):
        make_report.main()
    assert len(list(tmp_path.glob("*/*.md"))) == len(list(tmp_path.glob("*/*.tex"))) == len(REPORTS)
