"""Create an executable reviewer notebook from released pilot outputs."""
import nbformat as nbf
from landscape.api import ROOT

def run():
    nb=nbf.v4.new_notebook()
    nb.metadata['kernelspec']=dict(display_name='Python 3',language='python',name='python3')
    nb.cells=[
        nbf.v4.new_markdown_cell('# Six-domain funding feasibility review\n\nExecuted live-query aggregates and local sample findings. Run from the repository root. No API key or network call is needed. See reports/PILOT_STUDY.md for scope and limitations.'),
        nbf.v4.new_code_cell("from pathlib import Path\nimport csv, json, math\nroot = Path.cwd()\nif not (root/'reports').exists():\n    root = root.parent\nsummary = json.loads((root/'reports/summary.json').read_text(encoding='utf8'))\nsummary"),
        nbf.v4.new_code_cell("def table(name):\n    with (root/'reports/tables'/f'{name}.csv').open(encoding='utf8') as f:\n        return list(csv.DictReader(f))\ncounts = table('population_counts')\nassert len(counts) == 48\nassert len({(r['entity'], r['domain'], r['strategy']) for r in counts}) == 48\nassert all(int(r['population_count']) >= 0 for r in counts)\ncounts[:4]"),
        nbf.v4.new_markdown_cell('Counts refer to exact query populations. Local sample money is conditional on observed amounts, never an estimate of worldwide spending. Fractional allocation must conserve one record per geography role, including Unknown.'),
        nbf.v4.new_code_cell("equity = table('equity_country')\nfor basis in {r['basis'] for r in equity}:\n    rows = [r for r in equity if r['basis'] == basis]\n    assert math.isclose(sum(float(r['fractional_count']) for r in rows), int(rows[0]['denominator']), abs_tol=1e-8)\nassert summary['priority_records'] == 30\nif (root/'reports/tables/priority_30_issues.csv').exists():\n    priority = table('priority_30_issues')\n    assert len(priority) == len({r['openalex_id'] for r in priority}) == 30\n    assert all(r['verification_status'] != 'verified_discrepancy' for r in priority)\n    print('Private priority-queue IDs also verified.')\nelse:\n    print('Item-level queue is private; verified its reported size in the public aggregate summary. See docs/DATA_ACCESS.md.')\nprint('Population structure and geographic conservation verified.')"),
        nbf.v4.new_code_cell("import sys\nsys.path.insert(0, str(root))\nfrom landscape.figures import run\nrun()\nfrom IPython.display import Image, display\ndisplay(Image(filename=str(root/'reports/figures/population_definition_counts.png')))"),
        nbf.v4.new_markdown_cell('Exact record-level regeneration, with local raw files: `python -m landscape.database`, then `python -m landscape.analyze`. The immutable response hashes and query parameters are in reports/query_manifest.json; the database excludes linked ID-only stubs from observed sample counts. Human classification and source adjudication remain pending.')
    ]
    nbf.validate(nb)
    nbf.write(nb,ROOT/'notebooks/03_landscape.ipynb')

if __name__=='__main__': run()
