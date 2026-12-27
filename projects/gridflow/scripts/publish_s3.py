from __future__ import annotations

import hashlib
import os
from pathlib import Path

import boto3

ROOT=Path(__file__).resolve().parents[1]
def sha256(path:Path)->str:
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): digest.update(block)
    return digest.hexdigest()
def publish_file(client,path:Path,bucket:str,prefix:str):
    checksum=sha256(path); key=f'{prefix}/{path.name}'
    client.upload_file(str(path),bucket,key,ExtraArgs={'ServerSideEncryption':'AES256','Metadata':{'sha256':checksum}})
    return {'bucket':bucket,'key':key,'sha256':checksum,'bytes':path.stat().st_size}
def main():
    raw_bucket=os.getenv('GRIDFLOW_RAW_BUCKET'); curated_bucket=os.getenv('GRIDFLOW_CURATED_BUCKET')
    if not raw_bucket or not curated_bucket: raise SystemExit('Defina GRIDFLOW_RAW_BUCKET e GRIDFLOW_CURATED_BUCKET.')
    region=os.getenv('AWS_REGION','sa-east-1'); client=boto3.client('s3',region_name=region)
    raw_files=[p for p in (ROOT/'data/raw').glob('*') if p.is_file() and p.name!='manifest.json']
    processed=[ROOT/'data/processed/gd_projects.csv',ROOT/'data/processed/quality_report.json']
    if not raw_files or not all(p.exists() for p in processed): raise SystemExit('Execute a coleta e a normalização antes de publicar no S3.')
    results=[]
    for path in raw_files: results.append(publish_file(client,path,raw_bucket,'aneel-gd/bronze'))
    for path in processed: results.append(publish_file(client,path,curated_bucket,'aneel-gd/silver'))
    for item in results: print(item)
if __name__=='__main__': main()
