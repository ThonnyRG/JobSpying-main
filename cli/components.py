from rich.align import Align
from rich.panel import Panel
from rich.table import Table

from cli.console import console


def show_title(text: str) -> None:
    panel = Panel(text, style="bold cyan", expand=False)
    console.print(Align.center(panel))


def show_options(options: list[str]) -> None:
    table = Table.grid(padding=(0, 1))
    for number, option in enumerate(options, start=1):
        table.add_row(f"{number}.-", option)
    console.print(Align.center(table), style="cyan")