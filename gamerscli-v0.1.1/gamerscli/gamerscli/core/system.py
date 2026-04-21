"""
GamersCLI - System Module
Light maintenance: temp cleanup, system health check.
Never deletes system files — only %TEMP% and Windows temp.
"""

import os
import shutil
import platform
import subprocess
from pathlib import Path
from rich.console import Console
from rich.table import Table
from gamerscli.utils.logger import logger

console = Console()


def _get_temp_dirs() -> list[Path]:
    """Return safe temp directories to clean."""
    dirs = []
    user_temp = Path(os.environ.get("TEMP", ""))
    win_temp = Path("C:/Windows/Temp")
    if user_temp.exists():
        dirs.append(user_temp)
    if win_temp.exists():
        dirs.append(win_temp)
    return dirs


def cleanup() -> None:
    """
    Delete files from %TEMP% and C:\\Windows\\Temp only.
    Skips locked/in-use files safely. Never touches system dirs.
    """
    console.print("\n[bold cyan]🧹 Running System Cleanup...[/bold cyan]\n")
    logger.info("Starting: system cleanup")

    temp_dirs = _get_temp_dirs()
    total_freed = 0
    total_errors = 0

    for temp_dir in temp_dirs:
        console.print(f"[bold]Cleaning:[/bold] {temp_dir}")
        freed = 0
        errors = 0

        for item in temp_dir.iterdir():
            try:
                if item.is_file() or item.is_symlink():
                    size = item.stat().st_size
                    item.unlink()
                    freed += size
                elif item.is_dir():
                    size = sum(f.stat().st_size for f in item.rglob("*") if f.is_file())
                    shutil.rmtree(item, ignore_errors=False)
                    freed += size
            except (PermissionError, OSError):
                errors += 1  # File in use — silently skip

        freed_mb = freed / (1024 * 1024)
        total_freed += freed
        total_errors += errors
        console.print(f"  [green]✓[/green] Freed ~{freed_mb:.1f} MB  [dim]({errors} file(s) skipped — in use)[/dim]")
        logger.info(f"Cleaned {temp_dir}: {freed_mb:.1f} MB freed, {errors} skipped")

    total_mb = total_freed / (1024 * 1024)
    console.print(f"\n[bold green]✓ Cleanup complete. Total freed: ~{total_mb:.1f} MB[/bold green]\n")
    logger.info(f"Cleanup done. Total freed: {total_mb:.1f} MB")


def temp_clear() -> None:
    """Alias for cleanup — clears temp files only."""
    cleanup()


def health() -> None:
    """
    Show a basic system health snapshot:
    - OS version
    - CPU, RAM
    - Disk usage (C: drive)
    - Running game-related processes
    """
    console.print("\n[bold cyan]🖥  System Health[/bold cyan]\n")
    logger.info("Starting: system health check")

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Key", style="bold cyan", width=22)
    table.add_column("Value")

    # OS
    table.add_row("OS", f"{platform.system()} {platform.release()} ({platform.version()})")
    table.add_row("Machine", platform.machine())
    table.add_row("Processor", platform.processor() or "Unknown")

    # RAM via WMIC
    try:
        result = subprocess.run(
            ["wmic", "computersystem", "get", "TotalPhysicalMemory"],
            capture_output=True, text=True
        )
        lines = [l.strip() for l in result.stdout.splitlines() if l.strip().isdigit()]
        if lines:
            ram_gb = int(lines[0]) / (1024 ** 3)
            table.add_row("RAM", f"{ram_gb:.1f} GB")
    except Exception:
        table.add_row("RAM", "Unknown")

    # Disk usage
    try:
        total, used, free = shutil.disk_usage("C:/")
        table.add_row("C: Drive", f"{used / (1024**3):.1f} GB used / {total / (1024**3):.1f} GB total  ({free / (1024**3):.1f} GB free)")
    except Exception:
        table.add_row("C: Drive", "Could not read disk info")

    # Python version
    table.add_row("Python", platform.python_version())

    console.print(table)

    # Check for common gaming processes
    console.print("\n[bold]Active Gaming Processes:[/bold]")
    gaming_procs = ["steam.exe", "discord.exe", "GeForceExperience.exe", "obs64.exe", "EpicGamesLauncher.exe"]
    try:
        result = subprocess.run(["tasklist"], capture_output=True, text=True)
        running = [p for p in gaming_procs if p.lower() in result.stdout.lower()]
        if running:
            for p in running:
                console.print(f"  [green]●[/green] {p}")
        else:
            console.print("  [dim]No common gaming apps detected running.[/dim]")
    except Exception:
        console.print("  [dim]Could not read process list.[/dim]")

    console.print()
    logger.info("Health check complete.")
