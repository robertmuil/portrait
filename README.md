# A Portrait of the Artist as a Set of Logical Statements

For design and broader project scope:
See logseq://graph/rlmnotes?page=project%2FA%20Portrait%20of%20the%20Artist%20as%20a%20Set%20of%20Logical%20Statements
See /home/robert/GDrive-robertmuil/Personal/notes/rlmnotes/pages/project%2FA Portrait of the Artist as a Set of Logical Statements.md


## Source Tracing

## Merging Inference

So it seems that providing multiple data files to `riot` does *not* merge them as graphs in the result - they are each processed separately and then just appended to the output, meaning duplication of prefixes and misordering of triples. Also probably means that the application of inference is incomplete.

## CLI: portrait (merge / infer / query)

This repository now includes a small Python CLI implemented with Typer. The CLI exposes these commands:

- `merge` — merge one or more Turtle files into a single Turtle file.
- `infer` — load the ontology + data and run OWL/RDFS closure (via `owlrl`) to produce an inferred TTL file.
- `query` — execute a SPARQL query file against a Turtle data file (prints TSV by default or JSON with `--json`).
- `run` — convenience command which runs `infer` then `query` against the inferred output.

The CLI entry point is `main:app` and if you install the project (editable install) you'll get a `portrait` console script.

Using `uv` to run & manage the environment
---------------------------------------

You mentioned you use `uv` as the Python package management toolset. Here are a few example commands using `uv` to run or install the project:

Run the CLI directly (no install):

```fish
# run CLI help
uv run python main.py --help

# run the full workflow (infer then query)
uv run python main.py run queries/rlm/q_rowans_guardians.rq
```

Install the project editable so you can call the `portrait` console script (examples — adapt if your `uv` variant uses different subcommands):

```fish
# install dependencies and project in editable mode (using pip through uv)
uv run python -m pip install -e .

# after install you can run the console script
portrait --help
portrait run queries/rlm/q_rowans_guardians.rq
```

If you prefer to add/remove packages using `uv` directly, you can use `uv`'s package management commands to add `typer`, `rdflib`, and `owlrl` to the environment, for example:

```fish
# add required packages to the active uv-managed environment (example syntax; adapt to your uv installation)
uv add typer rdflib owlrl

# remove a package
uv remove owlrl
```

If your local `uv` installation uses different subcommands, replace the subcommand names above with the corresponding `uv` commands you use to run python or add/remove packages.

Tip: you can still use `python -m pip` or a virtualenv if you prefer; the examples above are provided to match a `uv`-centric workflow.
