from __future__ import annotations

import hashlib
import json
import ssl
import urllib.parse
import urllib.request
import zipfile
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
    # nosec B310: scheme and authority are validated above; TLS uses the default trust store.
    return urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context())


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


def main():
    payload = json.loads(fetch(API))
    if not payload.get("success"):
        raise RuntimeError("CKAN package_show não retornou success=true")
    resources = payload["result"]["resources"]
    candidates = [
        resource
        for resource in resources
        if str(resource.get("format", "")).lower() in {"csv", "parquet", "zip"}
    ]
    if not candidates:
        raise RuntimeError("Nenhum recurso CSV, Parquet ou ZIP encontrado no catálogo")
    candidates.sort(
        key=lambda resource: {
            "csv": 0,
            "zip": 1,
            "parquet": 2,
        }.get(str(resource.get("format", "")).lower(), 9)
    )
    resource = candidates[0]
    ext = str(resource.get("format", "csv")).lower()
    suffix = ".zip" if ext == "zip" else (".parquet" if ext == "parquet" else ".csv")
    path = RAW / ("aneel_gd" + suffix)
    size, digest = download_to(resource["url"], path)
    manifest = {
        "dataset_id": PACKAGE,
        "resource_id": resource.get("id"),
        "resource_name": resource.get("name"),
        "url": resource.get("url"),
        "format": ext,
        "bytes": size,
        "sha256": digest,
    }
    (RAW / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if ext == "zip":
        with zipfile.ZipFile(path) as archive:
            csvs = [name for name in archive.namelist() if name.lower().endswith(".csv")]
            if not csvs:
                raise RuntimeError("ZIP não contém CSV")
            chosen = max(csvs, key=lambda name: archive.getinfo(name).file_size)
            (RAW / "aneel_gd.csv").write_bytes(archive.read(chosen))
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
