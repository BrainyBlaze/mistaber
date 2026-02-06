"""CLI for Mistaber Validator Dashboard."""

import os
import webbrowser
from pathlib import Path

import click
import uvicorn


@click.group()
def cli():
    """Mistaber Validator Dashboard CLI."""
    pass


@cli.command()
@click.option(
    "--ontology",
    "-o",
    type=click.Path(exists=True),
    default="./mistaber/ontology",
    help="Path to ontology directory",
)
@click.option("--port", "-p", type=int, default=8080, help="Port to serve on")
@click.option("--host", "-h", type=str, default="127.0.0.1", help="Host to bind to")
@click.option("--no-browser", is_flag=True, help="Don't open browser automatically")
def serve(ontology: str, port: int, host: str, no_browser: bool):
    """Start the validator dashboard server."""
    os.environ["MISTABER_ONTOLOGY_PATH"] = str(Path(ontology).resolve())

    click.echo("Starting Mistaber Validator Dashboard...")
    click.echo(f"  Ontology: {ontology}")
    click.echo(f"  URL: http://{host}:{port}")

    if not no_browser:
        webbrowser.open(f"http://{host}:{port}")

    uvicorn.run(
        "dashboard.api.main:app",
        host=host,
        port=port,
        reload=True,
    )


if __name__ == "__main__":
    cli()
