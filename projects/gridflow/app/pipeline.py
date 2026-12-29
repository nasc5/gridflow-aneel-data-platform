from __future__ import annotations

import re
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

ALIASES={
 "project_id":["CodEmpreendimento","project_id","codigoempreendimento"],
 "reference_month":["AnmPeriodoReferencia","reference_month","periodo_referencia"],
 "source":["DscFonteGeracao","source","fontegeracao"],
 "technology":["SigTipoGeracao","technology","tipogeracao"],
 "capacity_kw":["MdaPotenciaInstaladakW","MdaPotenciaInstaladaKW","MdaPotenciaInstalada","capacity_kw","potenciainstalada"],
 "municipality":["NomMunicipio","municipality","municipio"],
 "state":["SigUF","state","uf"],
 "distributor":["SigAgente","NomAgente","distributor","distribuidora"],
}
def norm(s): return re.sub(r'[^a-z0-9]','',str(s).lower())
def map_columns(columns):
    normalized={norm(c):c for c in columns}; out={}
    for target,candidates in ALIASES.items():
        for candidate in candidates:
            if norm(candidate) in normalized: out[target]=normalized[norm(candidate)]; break
    return out
def parse_reference_month(values):
    raw=values.astype('string').str.strip()
    compact=raw.str.fullmatch(r'\d{6}',na=False)
    parsed=pd.to_datetime(raw,errors='coerce',format='%Y%m')
    other=~compact
    parsed.loc[other]=pd.to_datetime(raw.loc[other],errors='coerce',dayfirst=True)
    return parsed.dt.to_period('M').dt.to_timestamp()
def normalize_frame(df: pd.DataFrame) -> tuple[pd.DataFrame,dict]:
    mapping=map_columns(df.columns)
    required={"project_id","reference_month","capacity_kw","municipality","state"}
    missing=required-set(mapping)
    if missing: raise ValueError(f"Campos obrigatórios não encontrados: {sorted(missing)}; colunas recebidas={list(df.columns)}")
    out=pd.DataFrame()
    for target,source in mapping.items(): out[target]=df[source]
    for col in ["source","technology","distributor"]:
        if col not in out: out[col]="unknown"
    out["reference_month"]=parse_reference_month(out.reference_month)
    out["capacity_kw"]=pd.to_numeric(out.capacity_kw.astype(str).str.replace(',','.',regex=False),errors="coerce")
    for col in ["municipality","state","source","technology","distributor","project_id"]:
        out[col]=out[col].astype("string").str.strip()
    before=len(out)
    out=out.dropna(subset=["project_id","reference_month","capacity_kw","municipality","state"])
    out=out[(out.capacity_kw>=0)&(out.state.str.len()==2)&(out.municipality.str.len()>0)&(out.project_id.str.len()>0)]
    duplicate_snapshots=int(out.duplicated(subset=["project_id","reference_month"]).sum())
    out=out.drop_duplicates(subset=["project_id","reference_month"],keep="last").reset_index(drop=True)
    report={"input_rows":before,"output_rows":len(out),"dropped_rows":before-len(out),"duplicate_project_month_records":duplicate_snapshots,"unique_projects":int(out.project_id.nunique()),"reference_months":int(out.reference_month.nunique()),"missing_required_columns":[]}
    out["reference_month"]=out.reference_month.dt.strftime('%Y-%m-%d')
    return out,report
def save_serving(df:pd.DataFrame, db_path:Path):
    db_path.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(db_path)) as con:
        df.to_sql('gd_projects',con,if_exists='replace',index=False)
        con.execute('CREATE INDEX IF NOT EXISTS idx_gd_municipality ON gd_projects(state,municipality)')
        con.execute('CREATE INDEX IF NOT EXISTS idx_gd_reference_month ON gd_projects(reference_month)')
        con.commit()
