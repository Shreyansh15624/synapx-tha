import typer
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from dotenv import load_dotenv

# Importing the core micro-modules
from core.parser import extract_text_from_pdf
from core.extractor import extract_structured_data
from core.router import route_claim

# Initializing the environment
load_dotenv()
app = typer.Typer(
    help="Synapx Automonous Insurance Claim Processing Agent",
    add_completion=False,
)
console = Console()

@app.command()
def process(
    target: Path = typer.Argument(
        ...,
        help="Path to a specific FNOL PDF file / a directory containing multiple PDFs",
        exists=True,
        resolve_path=True,
    ),
    output_dir: Path = typer.Option(
        Path("./output"),
        "--output",
        "-o",
        help="Directory to save the resulting JSON payloads"
    ),
    engine: str = typer.Option(
        "gemini",
        "--engine",
        "-e",
        help="The extraction engine to use: 'gemini' or 'ollama'."
    ),
    model: str = typer.Option(
        "llama3",
        "--model",
        "-m",
        help="The local model name if using the 'ollama' engine."
    )
):
    """
    This function ingests FNOL documents, extracts structured fields via the Gemini API & determines routing.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Determines if the target is a single file / directory
    files_to_process = [target] if target.is_file() else list(target.glob("*.pdf"))

    if not files_to_process:
        console.print(f"[bold red]Error:[/] No PDF files found at [yellow]{target}[/yellow]\n")
        raise typer.Exit(code=1)
    
    console.print(f"[bold cyan]Found: {len(files_to_process)} document(s) to process.[/bold cyan]\n")

    for file_path in files_to_process:
        console.rule(f"[bold blue]Processing: {file_path.name}[/bold blue]")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            # Stage-1: Document Ingestion
            task_parse = progress.add_task(description="Extracting raw text from PDF...", total=None)
            raw_text = extract_text_from_pdf(file_path)
            progress.update(task_parse, completed=True, description="[bold green]✔️ Text extracted[/bold green]")

            # Stage-2: Extraction & Structuring (LLM)
            task_extract = progress.add_task(description=f"Structuring data with {engine.upper()}...", total=None)
            structured_claim = extract_structured_data(raw_text, engine=engine, local_model=model)
            progress.update(task_extract, completed=True, description="[bold green]✔️ Data structured[/bold green]")

            # Stage-3: Validation & Routing
            task_route = progress.add_task(description="Applying Synapx routing rules...", total=None)
            final_output = route_claim(structured_claim)
            progress.update(task_route, completed=True, description="[bold green]✔️ Routing complete[/bold green]")
        
        # Stage-4: Interface & Execution
        # Print the final JSON to the terminal beautifully
        json_output = final_output.model_dump_json(indent=2)
        console.print(Panel(json_output, title="Agent Output", border_style="green", expand=False))

        # Saving to Disk
        out_file = output_dir / f"{file_path.stem}_result.json"
        out_file.write_text(json_output)
        console.print(f"💾 [dim]Result saved to {out_file}[/dim]\n")

if __name__=="__main__":
    app()