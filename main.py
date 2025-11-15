"""Compatibility shim: re-export the package CLI for backwards compatibility.

The project now exposes the CLI as the importable package
`portrait.main:app`. We keep this module so that references to
``main:app`` (older layout) continue to work while consumers migrate.
"""

from portrait.main import app  # re-export the Typer app

if __name__ == "__main__":
    app()
