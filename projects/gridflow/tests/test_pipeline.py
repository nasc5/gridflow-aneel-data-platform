import pandas as pd

from projects.gridflow.app.pipeline import normalize_frame


def test_normalize_and_deduplicate_monthly_snapshots():
    raw = pd.DataFrame(
        [
            {
                "CodEmpreendimento": "a",
                "AnmPeriodoReferencia": "202001",
                "DscFonteGeracao": "solar",
                "MdaPotenciaInstaladakW": "5,5",
                "NomMunicipio": "Joao Pessoa",
                "SigUF": "PB",
            },
            {
                "CodEmpreendimento": "a",
                "AnmPeriodoReferencia": "202001",
                "DscFonteGeracao": "solar",
                "MdaPotenciaInstaladakW": "5,5",
                "NomMunicipio": "Joao Pessoa",
                "SigUF": "PB",
            },
            {
                "CodEmpreendimento": "a",
                "AnmPeriodoReferencia": "202002",
                "DscFonteGeracao": "solar",
                "MdaPotenciaInstaladakW": "5,5",
                "NomMunicipio": "Joao Pessoa",
                "SigUF": "PB",
            },
            {
                "CodEmpreendimento": "b",
                "AnmPeriodoReferencia": "bad",
                "DscFonteGeracao": "wind",
                "MdaPotenciaInstaladakW": "-1",
                "NomMunicipio": "Recife",
                "SigUF": "PE",
            },
        ]
    )
    clean, report = normalize_frame(raw)
    assert len(clean) == 2 and clean.iloc[0].capacity_kw == 5.5
    assert report["duplicate_project_month_records"] == 1
    assert report["unique_projects"] == 1


def test_missing_required_column():
    try:
        normalize_frame(pd.DataFrame({"foo": [1]}))
    except ValueError as exc:
        assert "Campos obrigatórios" in str(exc)
    else:
        raise AssertionError("Expected validation error")
