"""CLI entrypoints."""

from __future__ import annotations

from pathlib import Path

import typer

from citation_skill.errors import CitationSkillError
from citation_skill.main import run_process

app = typer.Typer(
    help=(
        "Conservative citation processing toolkit. "
        "Read .txt/.md references, query providers, merge canonical metadata, "
        "and write records/report/export files."
    )
)


@app.callback()
def main() -> None:
    """CLI root."""


@app.command()
def process(
    input_path: Path = typer.Argument(..., exists=True, file_okay=True, dir_okay=False),
    out_dir: Path = typer.Option(..., "--out-dir", file_okay=False, dir_okay=True, help="Output directory for records/report/export files."),
    settings_path: Path | None = typer.Option(None, "--settings-path", help="Path to settings.local.toml."),
    debug: bool = typer.Option(False, "--debug", help="Keep full query/match trace in records.json."),
    max_candidates: int | None = typer.Option(None, "--max-candidates", help="Maximum candidates fetched per provider."),
    provider: list[str] = typer.Option(None, "--provider", help="Restrict provider usage, repeatable. Example: --provider openalex --provider crossref"),
) -> None:
    """Process a reference file and write canonical outputs."""
    try:
        records = run_process(
            input_path,
            out_dir,
            settings_path=str(settings_path) if settings_path else None,
            provider_names=set(provider) if provider else None,
            max_candidates=max_candidates,
            debug=debug,
        )
    except CitationSkillError as exc:
        typer.secho(f"Error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2) from exc
    except OSError as exc:
        typer.secho(f"Error: unable to access file or directory: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(f"Processed {len(records)} reference(s).")
    typer.echo(f"Wrote: {out_dir / 'records.json'}")
    typer.echo(f"Wrote: {out_dir / 'report.md'}")


if __name__ == "__main__":
    app()
