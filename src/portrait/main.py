from __future__ import annotations

import json
from pathlib import Path

import typer
from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph

app = typer.Typer(help="Portrait RDF helper: merge, infer, and run SPARQL queries")

# Module-level typer defaults to avoid function calls in argument defaults.
_INPUTS_ARG = typer.Argument(
    ...,
    help="Input file paths or glob patterns to merge",
)
_OUTPUT_MERGE = typer.Option(
    None,
    "-o",
    "--output",
    help="Output TTL file (default: merged.ttl in same folder as first input)",
)
_ONTOLOGY_OPT = typer.Option(
    ["models/portrait_ontology.ttl"],
    "-m",
    "--model",
    help="Ontology/model TTL file(s) or glob pattern",
)
_DATA_OPT = typer.Option(
    ["data/rlm/*.ttl"],
    "-d",
    "--data",
    help="Data TTL file(s) or glob pattern",
)
_OUTPUT_INFER = typer.Option(
    None,
    "-o",
    "--output",
    help="Output TTL file (default: inferred.ttl in same folder as first data file)",
)
_QUERY_FILE_ARG = typer.Argument(..., exists=True, readable=True)
_DATA_FILE_OPT = typer.Option(
    Path("inferred.ttl"),
    "-d",
    "--data",
    help="RDF data file (Turtle) to query",
)
_OUTPUT_JSON = typer.Option(
    False,  # noqa: FBT003
    "--json",
    help="Output results as JSON instead of TSV",
)
_INTERMEDIATE_PATH = typer.Option(
    Path("inferred.ttl"),
    "-i",
    "--inferred",
    help="Intermediate inferred TTL path",
)


def _expand_globs(patterns: list[str]) -> list[Path]:
    """Expand glob patterns into a list of existing Paths, preserving order."""
    paths: list[Path] = []
    for p in patterns:
        ppath = Path(p)
        if any(ch in p for ch in "*?[]"):
            matches = (
                sorted(ppath.parent.glob(ppath.name)) if ppath.parent.exists() else []
            )
            paths.extend(matches)
        elif ppath.exists():
            paths.append(ppath)
        else:
            # allow non-existent patterns to be ignored
            continue
    return paths


@app.command()
def merge(
    inputs: list[str] = _INPUTS_ARG,
    output: Path | None = _OUTPUT_MERGE,
) -> None:
    """Merge multiple Turtle files into a single Turtle file."""
    files = _expand_globs(inputs)
    if not files:
        typer.echo("No input files found.", err=True)
        raise typer.Exit(1)

    # If no output path provided, use merged.ttl in the
    # same directory as the first input
    if output is None:
        output = files[0].parent / "merged.ttl"

    g = Graph()
    for f in files:
        typer.echo(f"Parsing {f}")
        g.parse(str(f), format="turtle")

    typer.echo(f"Serializing merged graph to {output}")
    g.serialize(destination=str(output), format="turtle")


@app.command()
def infer(
    ontology: list[str] = _ONTOLOGY_OPT,
    data: list[str] = _DATA_OPT,
    output: Path | None = _OUTPUT_INFER,
) -> None:
    """Run OWL/RDFS inference over ontology + data and write an inferred Turtle file.

    Uses the `owlrl` implementation (OWLRL) to expand the graph in-memory.
    """
    files = _expand_globs(ontology) + _expand_globs(data)
    if not files:
        typer.echo("No ontology or data files found to infer.", err=True)
        raise typer.Exit(1)

    # If no output path provided, use inferred.ttl in the
    # same directory as the first data file
    if output is None:
        data_files = _expand_globs(data)
        if data_files:
            output = data_files[0].parent / "inferred.ttl"
        else:
            output = Path("inferred.ttl")

    g = Graph()
    for f in files:
        typer.echo(f"Loading {f}")
        g.parse(str(f), format="turtle")

    typer.echo("Running OWL/RDFS closure (this may take a moment)")
    DeductiveClosure(OWLRL_Semantics).expand(g)

    typer.echo(f"Serializing inferred graph to {output}")
    g.serialize(destination=str(output), format="turtle")


@app.command()
def query(
    query_file: Path = _QUERY_FILE_ARG,
    data_file: Path = _DATA_FILE_OPT,
    output_json: bool = _OUTPUT_JSON,
) -> None:
    """Execute a SPARQL query file against an RDF data file and print results.

    By default prints TSV rows; use --json to output JSON array of bindings.
    """
    if not data_file.exists():
        typer.echo(f"Data file not found: {data_file}", err=True)
        raise typer.Exit(1)

    g = Graph()
    typer.echo(f"Loading data from {data_file}")
    g.parse(str(data_file), format="turtle")

    q = query_file.read_text(encoding="utf-8")
    typer.echo(f"Running query {query_file}")
    res = g.query(q)

    vars = list(res.vars)
    if output_json:
        out = []
        for row in res:
            item = {
                str(var): (str(val) if val is not None else None)
                for var, val in zip(vars, row, strict=False)
            }
            out.append(item)
        typer.echo(json.dumps(out, indent=2))
    else:
        # TSV header
        typer.echo("\t".join(str(v) for v in vars))
        for row in res:
            typer.echo("\t".join(str(x) if x is not None else "" for x in row))


@app.command()
def run(
    query_file: Path = _QUERY_FILE_ARG,
    ontology: list[str] = _ONTOLOGY_OPT,
    data: list[str] = _DATA_OPT,
    intermediate: Path = _INTERMEDIATE_PATH,
    output_json: bool = _OUTPUT_JSON,
) -> None:
    """Run inference (ontology+data -> inferred.ttl) then execute the given SPARQL query against it."""
    # run infer
    infer.callback(ontology=ontology, data=data, output=intermediate)
    # run query
    query.callback(
        query_file=query_file,
        data_file=intermediate,
        output_json=output_json,
    )


if __name__ == "__main__":
    app()
