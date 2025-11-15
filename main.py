from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import List

import typer
from rdflib import Graph

try:
    from owlrl import DeductiveClosure, OWLRL_Semantics
except Exception:  # pragma: no cover - handled at runtime
    DeductiveClosure = None
    OWLRL_Semantics = None

app = typer.Typer(help="Portrait RDF helper: merge, infer, and run SPARQL queries")


def _expand_globs(patterns: List[str]) -> List[Path]:
    """Expand glob patterns into a list of existing Paths, preserving order."""
    paths: List[Path] = []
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
    inputs: List[str] = typer.Argument(
        ..., help="Input file paths or glob patterns to merge"
    ),
    output: Path = typer.Option(
        Path("merged.ttl"), "-o", "--output", help="Output TTL file"
    ),
):
    """Merge multiple Turtle files into a single Turtle file."""
    files = _expand_globs(inputs)
    if not files:
        typer.echo("No input files found.", err=True)
        raise typer.Exit(1)

    g = Graph()
    for f in files:
        typer.echo(f"Parsing {f}")
        g.parse(str(f), format="turtle")

    typer.echo(f"Serializing merged graph to {output}")
    g.serialize(destination=str(output), format="turtle")


@app.command()
def infer(
    ontology: List[str] = typer.Option(
        ["models/portrait_ontology.ttl"],
        "-m",
        "--model",
        help="Ontology/model TTL file(s) or glob pattern",
    ),
    data: List[str] = typer.Option(
        ["data/rlm/*.ttl"], "-d", "--data", help="Data TTL file(s) or glob pattern"
    ),
    output: Path = typer.Option(
        Path("inferred.ttl"),
        "-o",
        "--output",
        help="Output TTL file where inferred triples are written",
    ),
):
    """Run OWL/RDFS inference over ontology + data and write an inferred Turtle file.

    Uses the `owlrl` implementation (OWLRL) to expand the graph in-memory.
    """
    if DeductiveClosure is None or OWLRL_Semantics is None:
        typer.echo(
            "Missing dependency `owlrl`. Install project dependencies first.", err=True
        )
        raise typer.Exit(2)

    files = _expand_globs(ontology) + _expand_globs(data)
    if not files:
        typer.echo("No ontology or data files found to infer.", err=True)
        raise typer.Exit(1)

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
    query_file: Path = typer.Argument(..., exists=True, readable=True),
    data_file: Path = typer.Option(
        Path("inferred.ttl"), "-d", "--data", help="RDF data file (Turtle) to query"
    ),
    output_json: bool = typer.Option(
        False, "--json", help="Output results as JSON instead of TSV"
    ),
):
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
                for var, val in zip(vars, row)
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
    query_file: Path = typer.Argument(..., exists=True, readable=True),
    ontology: List[str] = typer.Option(
        ["models/portrait_ontology.ttl"],
        "-m",
        "--model",
        help="Ontology/model TTL file(s) or glob pattern",
    ),
    data: List[str] = typer.Option(
        ["data/rlm/*.ttl"], "-d", "--data", help="Data TTL file(s) or glob pattern"
    ),
    intermediate: Path = typer.Option(
        Path("inferred.ttl"), "-i", "--inferred", help="Intermediate inferred TTL path"
    ),
    output_json: bool = typer.Option(
        False, "--json", help="Output query results as JSON instead of TSV"
    ),
):
    """Run inference (ontology+data -> inferred.ttl) then execute the given SPARQL query against it."""
    # run infer
    infer.callback(ontology=ontology, data=data, output=intermediate)
    # run query
    query.callback(
        query_file=query_file, data_file=intermediate, output_json=output_json
    )


if __name__ == "__main__":
    app()
