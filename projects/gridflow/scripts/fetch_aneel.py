from __future__ import annotations

import hashlib
import json
import re
import ssl
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

PACKAGE = "relacao-de-empreendimentos-de-geracao-distribuida"
API = "https://dadosabertos.aneel.gov.br/api/3/action/package_show?id=" + PACKAGE
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)


def _open_https(url: str, timeout: int):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Apenas URLs HTTPS válidas são permitidas para downloads.")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "GridFlow-Portfolio/1.0 (open-data research)"},
    )
    return urllib.request.urlopen(  # nosec B310
        req, timeout=timeout, context=ssl.create_default_context()
    )


def fetch(url, timeout=120):
    with _open_https(url, timeout) as response:
        return response.read()


def download_to(url, path, timeout=600):
    digest = hashlib.sha256()
    size = 0
    with _open_https(url, timeout) as response, open(path, "wb") as target:
        while True:
            block = response.read(1024 * 1024)
            if not block:
                break
            target.write(block)
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def select_main_resource(resources):
    """Select the general MMGD dataset, never a technology-specific file."""
    candidates = []
    for resource in resources:
        fmt = str(resource.get("format", "")).lower().strip()
        identity = " ".join(
            str(resource.get(key, "")) for key in ("name", "description", "url")
        ).lower()
        normalized = re.sub(r"[^a-z0-9]+", "-", identity)
        is_general_dataset = (
            "empreendimento-geracao-distribuida" in normalized
            or "empreendimento-geracao-distribuida" in identity.replace("_", "-")
        )
        is_technical_subset = "informacoes-tecnicas" in normalized
        if is_general_dataset and not is_technical_subset and fmt in {"parquet", "zip", "csv"}:
            candidates.append(resource)

    if not candidates:
        raise RuntimeError(
            "O catálogo CKAN não apresentou o recurso geral "
            "'empreendimento-geracao-distribuida' em Parquet, ZIP ou CSV."
        )

    priority = {"parquet": 0, "zip": 1, "csv": 2}
    candidates.sort(
        key=lambda resource: (
            priority.get(str(resource.get("format", "")).lower().strip(), 9),
            str(resource.get("name", "")).lower(),
        )
    )
    return candidates[0]


def main():
    payload = json.loads(fetch(API))
    if not payload.get("success"):
        raise RuntimeError("CKAN package_show não retornou success=true")

    resources = payload["result"]["resources"]
    resource = select_main_resource(resources)
    ext = str(resource.get("format", "csv")).lower().strip()
    suffix = ".zip" if ext == "zip" else (".parquet" if ext == "parquet" else ".csv")
    path = RAW / ("aneel_gd" + suffix)
    size, digest = download_to(resource["url"], path)

    manifest = {
        "dataset_id": PACKAGE,
        "dataset_title": payload["result"].get("title"),
        "dataset_url": "https://dadosabertos.aneel.gov.br/dataset/" + PACKAGE,
        "resource_id": resource.get("id"),
        "resource_name": resource.get("name"),
        "resource_url": resource.get("url"),
        "format": ext,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "bytes": size,
        "sha256": digest,
    }
    (RAW / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    if ext == "zip":
        with zipfile.ZipFile(path) as archive:
            csvs = [
                name for name in archive.namelist()
                if name.lower().endswith(".csv") and not name.endswith("/")
            ]
            if not csvs:
                raise RuntimeError("ZIP não contém CSV")
            chosen = max(csvs, key=lambda name: archive.getinfo(name).file_size)
            (RAW / "aneel_gd.csv").write_bytes(archive.read(chosen))

    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
