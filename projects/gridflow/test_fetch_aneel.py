from __future__ import annotations

import pandas as pd
import pytest

from projects.gridflow.app.pipeline import normalize_frame
from projects.gridflow.scripts.fetch_aneel import select_main_resource


def test_select_main_resource_ignores_technology_specific_csv():
    resources = [
        {
            "name": "empreendimento-gd-informacoes-tecnicas-eolica.csv",
            "format": "CSV",
            "url": "https://example.org/empreendimento-gd-informacoes-tecnicas-eolica.csv",
        },
        {
            "name": "empreendimento-geracao-distribuida.zip",
            "format": "ZIP",
            "url": "https://example.org/empreendimento-geracao-distribuida.zip",
        },
        {
            "name": "empreendimento-geracao-distribuida.parquet",
            "format": "PARQUET",
            "url": "https://example.org/empreendimento-geracao-distribuida.parquet",
        },
    ]

    selected = select_main_resource(resources)
    assert selected["format"].lower() == "parquet"
    assert "informacoes-tecnicas" not in selected["name"]


def test_select_main_resource_fails_closed_without_general_dataset():
    resources = [
        {
            "name": "empreendimento-gd-informacoes-tecnicas-eolica.csv",
            "format": "CSV",
            "url": "https://example.org/technical.csv",
        }
    ]

    with pytest.raises(RuntimeError, match="recurso geral"):
        select_main_resource(resources)


def test_normalize_frame_accepts_official_aneel_main_dataset_columns():
    source = pd.DataFrame(
        {
            "CodEmpreendimento": ["GD-001"],
            "AnmPeriodoReferencia": ["01/2024"],
            "MdaPotenciaInstalada": ["12,50"],
            "NomMunicipio": ["João Pessoa"],
            "SigUF": ["PB"],
        }
    )

    normalized, report = normalize_frame(source)

    assert len(normalized) == 1
    assert normalized.loc[0, "project_id"] == "GD-001"
    assert normalized.loc[0, "municipality"] == "João Pessoa"
    assert normalized.loc[0, "state"] == "PB"
    assert normalized.loc[0, "capacity_kw"] == 12.5
    assert report["output_rows"] == 1
