import time

from rich.console import Console
from rich.live import Live
from rich.text import Text


def countdown_timer(seconds):
    console = Console()
    with Live(refresh_per_second=1) as live:
        for remaining in range(seconds, -1, -1):
            minutes, secs = divmod(remaining, 60)
            time_str = f"{minutes:02d}:{secs:02d}"
            timer_text = Text(f"⏳ Time remaining: {time_str}", style="bold green")
            live.update(timer_text)
            time.sleep(1)
        console.print("[bold red]✅ 15 minutes completed![/bold red]")
