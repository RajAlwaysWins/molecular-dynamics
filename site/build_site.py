"""Build the standalone results page from the measured values."""
import argparse
import json
import tomllib
from html import escape
from pathlib import Path
from string import Template

SITE = Path(__file__).resolve().parent


def rows(values, numeric_from, run_headers=False):
    rendered = []
    for row in values:
        cells = []
        for index, value in enumerate(row):
            value = escape(str(value))
            if run_headers and index == 0:
                label = escape(f"Run {row[0]}, {row[1]}, {row[2]}")
                cells.append(f'<th scope="row" aria-label="{label}">{value}</th>')
            elif index >= numeric_from:
                cells.append(f'<td class="num">{value}</td>')
            else:
                cells.append(f"<td>{value}</td>")
        rendered.append("<tr>" + "".join(cells) + "</tr>")
    return "\n".join(rendered)


def alignment_finding(sensitivity, dyes):
    seven, core = "tm6_rmsd_tm", "tm6_rmsd_alt"
    means = {
        (row["arrangement"], row["metric"], row["window"], row["state"]): row["mean"]
        for row in sensitivity if row["metric"] in (seven, core)
    }

    def contrast(dye, metric, window):
        return means[dye, metric, window, "active"] - means[dye, metric, window, "inactive"]

    increases = " and ".join(
        f"{contrast(dye, core, 'Frames 0–999') - contrast(dye, seven, 'Frames 0–999'):.2f} Å with {label}"
        for dye, label in dyes.items()
    )
    largest_window_change = max(
        abs(contrast(dye, metric, "Frames 0–499") - contrast(dye, metric, "Frames 500–999"))
        for dye in dyes for metric in (seven, core)
    )
    return (
        "Fitting TM1–4 and TM7 (the core fit) increased the active-like minus inactive-like TM6 RMSD contrast "
        f"by {increases}, compared with the seven-helix fit. Across both fits and dye arrangements, "
        f"switching between the two 500-frame halves changed that contrast by at most {largest_window_change:.2f} Å."
    )


def figure(key, asset):
    path = escape(asset["src"])
    mobile = asset.get("mobile_src")
    img = f'<img src="{path}" alt="{escape(asset["alt"])}">'
    if mobile:
        img = f'<picture><source media="(max-width: 620px)" srcset="{escape(mobile)}">{img}</picture>'
    return (
        f'<figure class="figure" id="figure-{key}">{img}'
        f'<figcaption>{escape(asset["caption"])} '
        f'<a class="figure-link" href="{path}" aria-label="Open full-size {escape(key)} figure">'
        "Open full-size figure</a></figcaption></figure>"
    )


def render(results):
    page = results["page"]
    copy = results["copy"]
    metrics = {item["id"]: item for item in results["metrics"]}
    primary = next(key for key, item in metrics.items() if item["primary"])
    conditions = results["conditions"]
    states = {item["id"]: item["label"] for item in conditions["states"]}
    dyes = {item["id"]: item["label"] for item in conditions["dye_arrangements"]}
    starts = {(row["metric"], row["arrangement"], row["state"]): row["value"]
              for row in results["starting_geometry"]}
    means = {(row["metric"], row["arrangement"], row["state"]): row["mean_of_means"]
             for row in results["summaries"]}

    contrast = rows((
        (label.removesuffix(" at 225"),
         f"{starts[primary, dye, 'active'] - starts[primary, dye, 'inactive']:+.2f} Å",
         f"{means[primary, dye, 'active'] - means[primary, dye, 'inactive']:+.2f} Å")
        for dye, label in dyes.items()
    ), 1)
    summaries = {
        metric: rows((
            (states[row["state"]], dyes[row["arrangement"]], row["n"],
             f"{starts[metric, row['arrangement'], row['state']]:.3f}",
             f"{row['mean_of_means']:.3f}", f"{row['min_of_means']:.3f}", f"{row['max_of_means']:.3f}")
            for row in results["summaries"] if row["metric"] == metric
        ), 2)
        for metric in metrics
    }
    replicates = {
        metric: rows((
            (row["replicate"], states[row["state"]], dyes[row["arrangement"]], row["n_frames"],
             *(f"{row['metrics'][metric][stat]:.3f}" for stat in ("mean", "sd", "min", "max")))
            for row in results["replicates"]
        ), 3, run_headers=True)
        for metric in metrics
    }
    sensitivity = rows((
        (metrics[row["metric"]]["label"], row["window"], row["alignment"], states[row["state"]],
         dyes[row["arrangement"]], f"{row['mean']:.3f}")
        for row in results["sensitivity"]
    ), 5)

    with (SITE.parent / "pyproject.toml").open("rb") as stream:
        dependencies = tomllib.load(stream)["project"]["dependencies"]
    mdanalysis_pin = next(item for item in dependencies if item.startswith("MDAnalysis=="))
    template = Template((SITE / "index.template.html").read_text(encoding="utf-8"))
    return template.substitute(
        title=escape(page["title"]),
        description=escape(page["meta_description"]),
        question=escape(page["question"]),
        source_url=escape(results["source"]["zenodo_url"]),
        facts="<hr>".join(
            f"<strong>{escape(fact['value'])}</strong><p>{escape(fact['label'])}</p>"
            for fact in results["facts"]
        ),
        finding=escape(copy["finding"]),
        alignment_finding=escape(alignment_finding(results["sensitivity"], dyes)),
        mdanalysis_version=escape(mdanalysis_pin.split("==", 1)[1]),
        contrast_rows=contrast,
        default_description=escape(metrics[primary]["description"]),
        default_summary=summaries[primary],
        default_replicates=replicates[primary],
        sensitivity_rows=sensitivity,
        metric_buttons="\n".join(
            f'<button type="button" data-metric="{escape(key)}" aria-pressed="{str(key == primary).lower()}">'
            f'{escape(metric["label"])}</button>'
            for key, metric in metrics.items()
        ),
        metric_templates="\n".join(
            f'<template id="metric-{escape(key)}">\n<p>{escape(metric["description"])}</p>\n'
            f'<table><tbody>{summaries[key]}</tbody></table>\n'
            f'<table><tbody>{replicates[key]}</tbody></table>\n</template>'
            for key, metric in metrics.items()
        ),
        methods="\n".join(f"<li>{escape(item)}</li>" for item in copy["methods"]),
        caveats="\n".join(f"<li>{escape(item)}</li>" for item in copy["caveats"]),
        links="\n".join(
            f'<a href="{escape(item.get("href") or item["url"])}">{escape(item["label"])}</a>'
            for item in results["downloads"] + results["sources"]
        ),
        **{f"{key}_figure": figure(key, asset) for key, asset in results["assets"].items()},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Validate that all linked local assets exist.")
    args = parser.parse_args()
    source = SITE / "results.json"
    if not source.is_file():
        parser.error("Run the coordinate analysis first to create site/results.json.")
    results = json.loads(source.read_text(encoding="utf-8"))
    if results["status"] != "ready" or not results["replicates"] or not results["copy"]["finding"]:
        parser.error("The analysis results are incomplete.")
    if args.strict:
        paths = [asset[key] for asset in results["assets"].values() for key in ("src", "mobile_src") if key in asset]
        paths.extend(item["href"] for item in results["downloads"])
        paths.extend(("../README.md", "../analyze.py"))
        missing = [path for path in paths if not (SITE / path).is_file()]
        if missing:
            parser.error("Missing local assets: " + ", ".join(missing))
    (SITE / "index.html").write_text(render(results), encoding="utf-8")
    print("Wrote site/index.html with standalone results.")


if __name__ == "__main__":
    main()
