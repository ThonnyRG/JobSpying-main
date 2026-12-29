from collections.abc import Callable

from rich.prompt import Prompt

from cli.components import show_options
from cli.console import console


def run_menu(actions: list[tuple[str, Callable[[], None]]]) -> None:
    labels = [label for label, _ in actions] + ["Exit"]
    choices = [str(number) for number in range(1, len(labels) + 1)]

    while True:
        show_options(labels)
        choice = int(Prompt.ask("Choose an option", console=console))

        if choice == len(labels):
            break

        _, action = actions[choice - 1]
        action()