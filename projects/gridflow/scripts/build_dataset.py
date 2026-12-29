import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))
from projects.gridflow.app.pipeline import normalize_frame, save_serving

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=None)
    args = parser.parse_args()
    if args.input:
        source = Path(args.input)
    else:
        parquet_source = ROOT / "data/raw/aneel_gd.parquet"
        csv_source = ROOT / "data/raw/aneel_gd.csv"
        source = parquet_source if parquet_source.exists() else csv_source
    if not source.exists():
        raise SystemExit(
            f"Arquivo não encontrado: {source}. Execute fetch_aneel.py ou informe --input."
        )
    if source.suffix.lower() == ".parquet":
        df = pd.read_parquet(source)
    else:
        try:
            df = pd.read_csv(source, sep=None, engine="python", encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(source, sep=None, engine="python", encoding="latin-1")
    clean, report = normalize_frame(df)
    output = ROOT / "data/processed"
    output.mkdir(parents=True, exist_ok=True)
    clean.to_csv(output / "gd_projects.csv", index=False)
    (output / "quality_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    save_serving(clean, ROOT / "data/gridflow.sqlite3")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
