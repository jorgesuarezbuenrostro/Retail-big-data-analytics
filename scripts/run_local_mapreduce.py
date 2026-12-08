"""Run the actual Streaming scripts locally; this is not a Hadoop cluster benchmark."""
from pathlib import Path
from data_files import ensure_retail_data
import gzip
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'retail'


def run_task(task, source, destination, work):
    mapped = work / f'mapped_{task}.tsv'
    ordered = work / f'ordered_{task}.tsv'
    with source.open('rb') as input_file, mapped.open('wb') as output_file:
        subprocess.run([sys.executable, str(ROOT / 'mapreduce' / f'mapper_task{task}.py')],
                       stdin=input_file, stdout=output_file, check=True)
    with mapped.open('rb') as input_file, ordered.open('wb') as output_file:
        subprocess.run(['sort'], stdin=input_file, stdout=output_file, check=True,
                       env={**os.environ, 'LC_ALL': 'C'})
    with ordered.open('rb') as input_file, destination.open('wb') as output_file:
        subprocess.run([sys.executable, str(ROOT / 'mapreduce' / f'reducer_task{task}.py')],
                       stdin=input_file, stdout=output_file, check=True)


def main():
    import pandas as pd
    import numpy as np
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='retail_streaming_') as temp:
        work = Path(temp)
        csv_path = work / 'online_retail.csv'
        with gzip.open(ensure_retail_data(ROOT), 'rb') as source, csv_path.open('wb') as target:
            shutil.copyfileobj(source, target)
        for task in [1, 2, 3]:
            run_task(task, csv_path, OUT / f'mapreduce_task{task}.tsv', work)
        run_task(4, OUT / 'mapreduce_task3.tsv', OUT / 'mapreduce_task4.tsv', work)

        # A mapper can receive a split without the CSV header. It must retain its first record.
        with csv_path.open(encoding='utf-8') as handle:
            header = next(handle)
            sample = ''.join(next(handle) for _ in range(3))
        for task in [1, 2, 3]:
            command = [sys.executable, str(ROOT / 'mapreduce' / f'mapper_task{task}.py')]
            without = subprocess.run(command, input=sample, text=True, capture_output=True, check=True).stdout
            with_header = subprocess.run(command, input=header + sample, text=True, capture_output=True, check=True).stdout
            assert without == with_header and len(without.splitlines()) == 3, f'Header handling failed for task {task}'

        data = pd.read_csv(csv_path)
        data = data[data.Country.notna() & data.Country.str.strip().ne('')]
        expected = [
            data.groupby('Country').size(),
            data[data.Quantity > 0].groupby('Country').Quantity.sum(),
            data[(data.Quantity > 0) & (data.UnitPrice > 0)].assign(value=lambda d: d.Quantity * d.UnitPrice).groupby('Country').value.sum()
        ]
        for task, reference in enumerate(expected, 1):
            result = pd.read_csv(OUT / f'mapreduce_task{task}.tsv', sep='\t', header=None, names=['Country', 'value']).set_index('Country').value
            assert set(result.index) == set(reference.index)
            tolerance = 0.006 if task == 3 else 0
            assert np.allclose(result.sort_index(), reference.sort_index(), rtol=0, atol=tolerance), f'Task {task} differs from pandas reference'
        ranking = pd.read_csv(OUT / 'mapreduce_task4.tsv', sep='\t', header=None, names=['Country', 'value'])
        assert ranking.Country.tolist() == expected[2].sort_values(ascending=False).head(10).index.tolist()
        report = {'status': 'passed', 'execution': 'local Python Streaming scripts with system sort',
                  'hadoop_cluster_reexecuted': False, 'input_lines': len(data), 'countries': int(data.Country.nunique()),
                  'checked': ['headerless input splits', 'line counts', 'positive quantities', 'positive-line revenue', 'global top 10']}
        (OUT / 'mapreduce_validation.json').write_text(json.dumps(report, indent=2) + '\n')
        print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
