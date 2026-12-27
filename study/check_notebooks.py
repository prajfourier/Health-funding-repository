"""Execute reviewer notebook in memory. Pass --private for exact snapshot replication."""
from pathlib import Path
import argparse
import sys
import asyncio
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--private',action='store_true')
args = parser.parse_args()
for path in sorted((root/'notebooks').glob('*.ipynb')):
    if 'private' in path.name and not args.private:
        continue
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    NotebookClient(notebook, timeout=120, kernel_name='python3',
                   shutdown_kernel='immediate').execute(cwd=str(root))
    print(path.name,'executed')
