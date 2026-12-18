# Local profiling

From the repository root, install the project's normal dependencies (`make sync`),
then run:

```sh
make profile
uv run python -m pstats reports/greetings.pstats
```

For a custom run, pass the iteration count and output path directly:

```sh
uv run python -m profiling.greetings --iterations 5000 --output /tmp/greetings.pstats
```

The profiler uses only the Python standard library; the greetings service still
requires the project's runtime dependencies. `--iterations` is a positive number
of service calls (default: 10000). `--output` defaults to `greetings.pstats`;
its parent directory must exist and an existing file is overwritten. Keep raw
profiles outside the repository or remove them after use.

Imports, logger configuration and input setup happen before profiling. The
workload cycles through four fixed names and calls the service directly; it does
not start a server or include HTTP, middleware, or startup. INFO logging builds
structured log records but a null handler discards them: formatting and output
I/O are not measured. Each call runs synchronously in one process. The input
sequence and call count are repeatable, not the timing values.

The two printed tables are sorted by cumulative time (function plus callees)
and internal time (function alone). In pstats, try `sort cumulative`, `stats 20`,
`sort time`, `stats 20`, `callers greet`, and `quit` for more detail. Compare
runs with the same Python version, environment, workload and iteration count;
look for recurring hot spots and call counts rather than treating tiny timing
changes as definitive. cProfile adds overhead and timings vary with the machine
and other activity. This is neither a throughput benchmark nor a CI performance
gate.

To investigate your own code, adapt `NAMES` and `workload` in
`profiling/greetings.py` to representative, deterministic inputs and calls.
Keep preparation outside `profiler.runcall`, document what is included, and use
an appropriate logging or I/O setup for the question being investigated. Avoid
real secrets in inputs or profiles; profile artifacts can contain file paths and
function names.
