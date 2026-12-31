"""Offline end-to-end analysis; never acquires data or invokes a model endpoint."""
import importlib
import platform
import sys
import importlib.metadata
from research_v2.common import *

def run():
    started=now();stages=[]
    for name in ['audit','analysis','missingness','topic_supplement','review','model_pipeline','geography','burden','independent_check','report','figures']:
        module=importlib.import_module('research_v2.'+name)
        entry=module.prepare if name in ['model_pipeline','burden'] else module.run
        entry();stages.append(dict(stage=name,status='passed',utc=now()))
    from research_v2.audit import check_preserved
    n=check_preserved()
    dump(OUT/'manifests/execution.json',dict(started_utc=started,ended_utc=now(),stages=stages,python=sys.version,
        platform=platform.platform(),packages={p:importlib.metadata.version(p) for p in ['numpy','scipy','statsmodels','matplotlib','openpyxl','pycountry','nbformat','nbclient','jsonschema']},
        frozen_files_preserved=n,runner_network_requests=0,runner_model_calls=0,
        separate_prior_acquisition_manifest='new_acquisition/topic_probe/execution.json',paid_api_charges_usd=0))
    print('Offline rebuild complete; preserved',n,'original files.')

if __name__=='__main__':run()
