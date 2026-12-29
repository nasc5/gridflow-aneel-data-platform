import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query

ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/'data/gridflow.sqlite3'
app=FastAPI(title='GridFlow API',version='1.0.0')
@app.get('/health')
def health(): return {'status':'ok','service':'gridflow'}

@app.get('/ready')
def readiness():
    if not DB.exists(): raise HTTPException(503,'Banco de dados ainda não foi preparado')
    try:
        with closing(sqlite3.connect(DB)) as con:
            con.execute('select 1').fetchone()
            con.execute('select count(*) from gd_projects').fetchone()
    except sqlite3.Error as exc:
        raise HTTPException(503,'Banco de dados indisponível ou sem tabela gd_projects') from exc
    return {'status':'ready'}
@app.get('/summary')
def summary():
    if not DB.exists(): raise HTTPException(503,'Execute o pipeline antes de consultar')
    with closing(sqlite3.connect(DB)) as con:
        latest=con.execute('select max(reference_month) from gd_projects').fetchone()[0]
        n=con.execute('select count(distinct project_id) from gd_projects where reference_month=?',(latest,)).fetchone()[0]
        cap=con.execute('select coalesce(sum(capacity_kw),0) from gd_projects where reference_month=?',(latest,)).fetchone()[0]
        states=con.execute('select state,count(distinct project_id) n from gd_projects where reference_month=? group by state order by n desc limit 10',(latest,)).fetchall()
    return {'reference_month':latest,'active_projects_in_snapshot':n,'installed_capacity_kw':round(cap,2),'top_states':[{'state':s,'projects':c} for s,c in states]}
@app.get('/municipalities')
def municipalities(state:str=Query(min_length=2,max_length=2),limit:int=Query(default=50,ge=1,le=500),offset:int=Query(default=0,ge=0,le=1000000)):
    if not DB.exists(): raise HTTPException(503,'Execute o pipeline antes de consultar')
    with closing(sqlite3.connect(DB)) as con:
        latest=con.execute('select max(reference_month) from gd_projects').fetchone()[0]
        total=con.execute('select count(*) from (select municipality from gd_projects where state=? and reference_month=? group by municipality)',(state.upper(),latest)).fetchone()[0]
        rows=con.execute('select municipality,count(distinct project_id) projects,sum(capacity_kw) capacity_kw from gd_projects where state=? and reference_month=? group by municipality order by projects desc, municipality asc limit ? offset ?', (state.upper(),latest,limit,offset)).fetchall()
    return {'state':state.upper(),'reference_month':latest,'items':[{'municipality':r[0],'projects':r[1],'capacity_kw':round(r[2] or 0,2)} for r in rows],'pagination':{'limit':limit,'offset':offset,'total':total,'has_more':offset+len(rows)<total}}
