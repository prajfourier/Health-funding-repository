"""Measure pilot normalization time and memory; no network traffic."""
import json
import time
import tracemalloc
from landscape.api import BASE, ROOT, save
from landscape.database import build

def run():
    started=time.perf_counter()
    tracemalloc.start()
    build()
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    try:
        import psutil
        memory=psutil.Process().memory_info()
        rss=memory.rss
        peak_rss=getattr(memory,'peak_wset',None)
    except ImportError:
        rss=peak_rss=None
    stats=json.loads((BASE/'clean/build.json').read_text())['tables']
    n=stats['observed_awards']+stats['observed_works']
    record=dict(seconds=time.perf_counter()-started,python_traced_peak_bytes=peak,process_rss_bytes=rss,process_peak_working_set_bytes=peak_rss,observed_awards_and_works=n,duckdb_engine_limit_mb=512,
                linear_python_memory_mb_150000=round(peak/n*150000/1e6,1),linear_python_memory_mb_300000=round(peak/n*300000/1e6,1),
                caveat='Pilot-only extrapolation with same entity/reference mix; excludes native memory in Python trace. Shared references, raw sizes, joins and spill change scaling. Not a large-volume validation.')
    save(ROOT/'reports/normalization_benchmark.json',record)
    print(json.dumps(record))

if __name__=='__main__':run()
