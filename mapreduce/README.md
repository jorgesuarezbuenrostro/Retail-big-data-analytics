# Hadoop Streaming exercises

| Task | Mapper output | Reducer result | Measurement |
| --- | --- | --- | --- |
| 1 | country, 1 | Sum by country | Invoice-line count |
| 2 | country, positive quantity | Sum by country | Positive quantity; independent of price |
| 3 | country, quantity × price | Sum by country | Positive quantities and positive unit prices |
| 4 | task 3 country totals | Global descending top 10 | Positive-line sales value |

The three CSV mappers skip an actual header only. Their first record is retained when an input split has no header. Country strings must be nonempty. The task 3 mapper emits six decimals to avoid rounding each line to pence before the country-level sum.

## Local verification

From the project root on a system with Python and `sort`:

```bash
python scripts/run_local_mapreduce.py
```

The harness executes the submitted-style mappers and reducers, performs a local shuffle, chains task 3 into task 4, and checks country totals against independently computed pandas values. Results are written under `results/retail/`. This is a functional check, not a distributed-computing benchmark.

## Hadoop/HDFS execution

Use your own running Hadoop environment. Set `HADOOP_STREAMING_JAR` to its actual streaming JAR path. From the project root, reconstruct the bundled archive and upload it:

```bash
python scripts/data_files.py
hdfs dfs -mkdir -p /user/retail_portfolio/input
hdfs dfs -put data/online_retail.csv.gz /user/retail_portfolio/input/
```

Example for task 3:

```bash
hadoop jar "$HADOOP_STREAMING_JAR" \
  -D mapreduce.job.reduces=1 \
  -files mapreduce/mapper_task3.py,mapreduce/reducer_task3.py \
  -input /user/retail_portfolio/input/online_retail.csv.gz \
  -output /user/retail_portfolio/output/task3 \
  -mapper "python3 mapper_task3.py" \
  -reducer "python3 reducer_task3.py"
```

Use task 1 or task 2's scripts and a distinct output directory for their respective aggregations. Hadoop output directories must not already exist.

Task 4 consumes task 3's aggregated output:

```bash
hadoop jar "$HADOOP_STREAMING_JAR" \
  -D mapreduce.job.reduces=1 \
  -files mapreduce/mapper_task4.py,mapreduce/reducer_task4.py \
  -input /user/retail_portfolio/output/task3/part-* \
  -output /user/retail_portfolio/output/task4 \
  -mapper "python3 mapper_task4.py" \
  -reducer "python3 reducer_task4.py"
```

Task 4 requires a single reducer for one global top-10 ranking. Its mapper places value first, and its reducer performs the final numeric descending sort over the country totals. The examples use one reducer for a straightforward educational run. The gzip source is not splittable; decompressing before HDFS ingestion is appropriate if the aim is to experiment with multiple input splits. No speedup is claimed from the supplied compressed-file run.
