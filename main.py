import webbrowser

import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.text import Text

from jobspy.JobSpy import COLUMNS, JobSearcher

console = Console()


def buscar_vacantes() -> pd.DataFrame:
    """Search for job vacancies and return a DataFrame with the results."""
    searcher = JobSearcher(
        search_term='',
        location="Mexico",
        country="mexico",
    )
    return searcher.get_job_vacancies()


def mostrar_vacante(vacante: pd.Series, numero: int, total: int) -> None:
    """Display a job vacancy in table format."""
    tabla = Table(title=f"Vacante {numero} de {total}", show_lines=True)
    tabla.add_column("Campo", style="bold cyan", no_wrap=True)
    tabla.add_column("Valor", overflow="fold")

    for columna in COLUMNS:
        valor = vacante[columna]
        texto = "No disponible" if pd.isna(valor) else str(valor)
        tabla.add_row(columna, Text(texto))

    console.print(tabla)


def ask_question() -> str:
    """Ask for a valid response: y, n or q."""
    while True:
        answer = input("Do you want to see the job posting? [y = yes / n = no / q = quit]: ")
        answer = answer.strip().lower()

        if answer in ("y", "yes"):
            return "y"
        if answer in ("n", "no"):
            return "n"
        if answer in ("q", "quit"):
            return "q"

        console.print("Invalid response.", style="yellow")


def main() -> None:
    console.print("Searching for job vacancies, this may take a while...", style="green")
    vacantes = buscar_vacantes()

    if vacantes.empty:
        console.print("No job vacancies found.", style="yellow")
        return

    total = len(vacantes)

    for numero, (_, vacante) in enumerate(vacantes.iterrows(), start=1):
        mostrar_vacante(vacante, numero, total)
        respuesta = ask_question()

        if respuesta == "q":
            break
        if respuesta == "y" and not webbrowser.open(vacante["job_url"]):
            console.print("Cannot open the browser. Copy the link from the table.", style="red")

    console.print("Finished reviewing job postings.", style="green")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\nProgram interrupted.", style="yellow")