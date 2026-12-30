import csv
import importlib.util
import json
from html.parser import HTMLParser
from pathlib import Path
from statistics import mean

SITE = Path(__file__).resolve().parents[1] / "site"
SPEC = importlib.util.spec_from_file_location("build_site", SITE / "build_site.py")
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


class PageContent(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.sources = []
        self.table_rows = {}
        self.cells = {}
        self.cell_value = None
        self.run_headers = []
        self.alignment = ""
        self.in_alignment = False
        self.links = []
        self.table = None
        self.in_template = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "template":
            self.in_template = True
        if self.in_template:
            return
        if tag == "a":
            self.links.append(attrs.get("href"))
        if tag == "p" and attrs.get("id") == "alignment-finding":
            self.in_alignment = True
        if tag == "img":
            self.images.append(attrs)
        if tag == "source":
            self.sources.append(attrs["srcset"])
        if tag == "table":
            self.table = attrs.get("id", "comparison")
            self.table_rows[self.table] = 0
            self.cells[self.table] = []
        if tag == "tr":
            self.table_rows[self.table] += 1
            self.cells[self.table].append([])
        if tag == "td" and self.table == "summary-table":
            self.cell_value = ""
        if tag == "th" and attrs.get("scope") == "row" and self.table == "replicate-table":
            self.run_headers.append(attrs.get("aria-label"))

    def handle_data(self, data):
        if self.in_alignment:
            self.alignment += data
        if self.cell_value is not None:
            self.cell_value += data

    def handle_endtag(self, tag):
        if tag == "template":
            self.in_template = False
        if self.in_template:
            return
        if tag == "table":
            self.table = None
        if tag == "td" and self.cell_value is not None:
            self.cells[self.table][-1].append(self.cell_value)
            self.cell_value = None
        if tag == "p":
            self.in_alignment = False


def test_published_html_contains_the_complete_default_story():
    results = json.loads((SITE / "results.json").read_text(encoding="utf-8"))
    html = BUILDER.render(results)
    assert html == (SITE / "index.html").read_text(encoding="utf-8")
    assert results["copy"]["finding"] in html
    assert all(f"+{value} Å" in html for value in ("8.69", "9.46", "8.96", "9.65"))
    assert "Waiting for" not in html
    page = PageContent()
    page.feed(html)
    assert len(page.images) == 3
    assert all(image["alt"] and (SITE / image["src"]).is_file() for image in page.images)
    assert len(page.sources) == 2
    assert all((SITE / source).is_file() for source in page.sources)
    assert page.table_rows == {"comparison": 3, "summary-table": 5, "replicate-table": 13, "sensitivity-table": 49}
    assert all(page.run_headers) and len(set(page.run_headers)) == 12
    for guide in ("../README.md", "../analyze.py"):
        assert guide in page.links and (SITE / guide).is_file()
    assert "MDAnalysis 2.11.0" in html


def test_published_alignment_and_run_limits_match_measurements():
    html = (SITE / "index.html").read_text(encoding="utf-8")
    page = PageContent()
    page.feed(html)
    with (SITE / "replicate_windows.csv").open(encoding="utf-8") as stream:
        samples = list(csv.DictReader(stream))

    def tm6_contrast(arrangement, metric, window):
        inactive, active = [
            mean(float(row["mean"]) for row in samples if
                 (row["arrangement"], row["metric"], row["window"], row["state"]) ==
                 (arrangement, metric, window, state))
            for state in ("inactive", "active")
        ]
        return active - inactive

    fits = ("tm6_rmsd_tm", "tm6_rmsd_alt")
    for arrangement, dye in (("label1", "Atto647N"), ("label2", "Alexa488")):
        seven, core = (tm6_contrast(arrangement, fit, "Frames 0–999") for fit in fits)
        assert f"{core - seven:.2f} Å with {dye} at 225" in page.alignment
    largest = max(
        abs(tm6_contrast(arrangement, fit, "Frames 0–499") - tm6_contrast(arrangement, fit, "Frames 500–999"))
        for fit in fits for arrangement in ("label1", "label2")
    )
    assert f"at most {largest:.2f} Å" in page.alignment
    assert html.index("Root-mean-square deviation (RMSD)") < html.index('id="alignment-finding"')

    values = [
        float(row["mean"]) for row in samples
        if (row["metric"], row["arrangement"], row["state"], row["window"]) ==
        ("r102_e228", "label2", "inactive", "Frames 0–999")
    ]
    published = next(row for row in page.cells["summary-table"] if row[:2] == ["Inactive-like", "Alexa488 at 225"])
    assert published[-2:] == [f"{min(values):.3f}", f"{max(values):.3f}"]
    assert published[-2] != published[-1]
