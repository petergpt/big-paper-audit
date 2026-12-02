"""Regenerate the explorer charts embedded in the README."""
import argparse
import json
from pathlib import Path

import claim_coverage
import field_results
import finding_types
import publication_years
import severity_citations


ROOT = Path(__file__).resolve().parents[2]
CHARTS = {
    "publication-years": publication_years.render,
    "publication-by-year": publication_years.render_annual,
    "field-results": field_results.render,
    "claim-coverage": claim_coverage.render,
    "finding-types": finding_types.render,
    "severity-citations": severity_citations.render,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register", type=Path, default=ROOT / "data/register.json")
    parser.add_argument("--output", type=Path, default=ROOT / "media/figures")
    args = parser.parse_args()
    with args.register.open(encoding="utf-8") as stream:
        register = json.load(stream)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, render in CHARTS.items():
        for mobile, suffix in ((False, ""), (True, "-mobile")):
            (args.output / f"{name}{suffix}.svg").write_text(
                render(register, mobile=mobile), encoding="utf-8"
            )


if __name__ == "__main__":
    main()
