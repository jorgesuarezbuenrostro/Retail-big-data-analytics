from pathlib import Path
import contextlib
import io
import json
import os
import traceback

root = Path(__file__).resolve().parents[1]
os.chdir(root)
path = root / 'notebooks/01_retail_spark_portfolio.ipynb'
book = json.loads(path.read_text())
scope = {'__name__': '__main__'}
execution = 0
for index, cell in enumerate(book['cells']):
    if cell['cell_type'] != 'code':
        continue
    execution += 1
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            exec(compile(''.join(cell['source']), f'notebook_cell_{index}', 'exec'), scope)
    except Exception as exc:
        cell['execution_count'] = execution
        cell['outputs'] = [{'output_type': 'stream', 'name': 'stdout', 'text': output.getvalue().splitlines(keepends=True)},
                           {'output_type': 'error', 'ename': type(exc).__name__, 'evalue': str(exc), 'traceback': traceback.format_exc().splitlines()}]
        path.write_text(json.dumps(book, ensure_ascii=False, indent=1) + '\n')
        raise
    cell['execution_count'] = execution
    cell['outputs'] = [{'output_type': 'stream', 'name': 'stdout', 'text': output.getvalue().splitlines(keepends=True)}]
    print(f'Executed cell {index}', flush=True)
    path.write_text(json.dumps(book, ensure_ascii=False, indent=1) + '\n')
print((root / 'results/retail/spark_run_summary.json').read_text(), flush=True)
