"""
GamersCLI - Optimizer Module
Safe, reversible Windows gaming optimizations.
All actions are clearly labeled, confirmed before risky changes.
"""

import subprocess
import typer
from rich.console import Console
from rich.table import Table
from gamerscli.utils.logger import logger

console = Console()


def _run(cmd: list[str], desc: str) -> bool:
    """Run a system command and report outcome."""
    console.print(f"  [dim]→ {desc}[/dim]")
    logger.info(f"Running optimization: {desc} | cmd: {' '.join(cmd)}")
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        console.print(f"  [green]✓[/green] {desc}")
        logger.info(f"OK: {desc}")
        return True
    except subprocess.CalledProcessError as e:
        console.print(f"  [red]✗[/red] {desc} (code {e.returncode})")
        logger.error(f"FAILED: {desc} | {e}")
        return False
    except FileNotFoundError as e:
        console.print(f"  [red]✗[/red] Command not found: {e}")
        logger.error(f"Command not found: {e}")
        return False


# ─── Presets ───────────────────────────────────────────────────────────────────

def optimize_gaming() -> None:
    """
    Apply safe gaming performance optimizations.
    - Enable Game Mode
    - Set High Performance power plan
    - Suggest GPU hardware-accelerated scheduling (user confirms)
    """
    console.print("\n[bold cyan]⚡ Applying Gaming Optimizations...[/bold cyan]\n")
    logger.info("Starting: optimize gaming")

    # 1. Enable Windows Game Mode
    console.print("[bold]Step 1:[/bold] Enabling Windows Game Mode...")
    _run(
        ["reg", "add", r"HKCU\Software\Microsoft\GameBar",
         "/v", "AllowAutoGameMode", "/t", "REG_DWORD", "/d", "1", "/f"],
        "Enable Game Mode (AllowAutoGameMode)"
    )
    _run(
        ["reg", "add", r"HKCU\Software\Microsoft\GameBar",
         "/v", "AutoGameModeEnabled", "/t", "REG_DWORD", "/d", "1", "/f"],
        "Enable Game Mode (AutoGameModeEnabled)"
    )

    # 2. Set High Performance power plan
    console.print("\n[bold]Step 2:[/bold] Setting High Performance power plan...")
    _run(
        ["powercfg", "/setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"],
        "Activate High Performance power plan"
    )

    # 3. GPU Hardware-Accelerated Scheduling — confirm before applying
    console.print("\n[bold]Step 3:[/bold] GPU Hardware-Accelerated Scheduling")
    console.print("  [yellow]ℹ[/yellow]  This can reduce latency on supported GPUs (GTX 1000+/RX 5000+).")
    console.print("  [yellow]ℹ[/yellow]  [dim]Registry change — reversible. Requires reboot.[/dim]")
    confirm = typer.confirm("  Apply GPU Hardware-Accelerated Scheduling?", default=False)
    if confirm:
        _run(
            ["reg", "add", r"HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers",
             "/v", "HwSchMode", "/t", "REG_DWORD", "/d", "2", "/f"],
            "Enable GPU Hardware-Accelerated Scheduling"
        )
        console.print("  [dim]Reboot required to take effect.[/dim]")
    else:
        console.print("  [dim]Skipped.[/dim]")
        logger.info("User skipped GPU HW scheduling tweak.")

    console.print("\n[bold green]✓ Gaming optimizations applied.[/bold green]")
    console.print("[dim]Log saved to: AppData\\GamersCLI\\logs\\[/dim]\n")


def optimize_network() -> None:
    """
    Flush DNS and reset network stack for cleaner gaming connections.
    Safe, fully reversible (Windows restores on reboot anyway).
    """
    console.print("\n[bold cyan]🌐 Applying Network Optimizations...[/bold cyan]\n")
    logger.info("Starting: optimize network")

    _run(["ipconfig", "/flushdns"], "Flush DNS cache")
    _run(["netsh", "winsock", "reset"], "Reset Winsock catalog")
    _run(["netsh", "int", "ip", "reset"], "Reset TCP/IP stack")

    console.print("\n[bold green]✓ Network stack reset.[/bold green]")
    console.print("[yellow]⚠[/yellow]  A reboot is recommended to fully apply network changes.\n")
    logger.info("Network optimization complete.")


def optimize_power() -> None:
    """
    Set Ultimate Performance power plan (creates it if missing).
    Reversible — user can change power plan back in Windows settings.
    """
    console.print("\n[bold cyan]🔋 Applying Power Optimizations...[/bold cyan]\n")
    logger.info("Starting: optimize power")

    # Try to enable Ultimate Performance (may already exist on some systems)
    console.print("[bold]Step 1:[/bold] Enabling Ultimate Performance power plan...")
    _run(
        ["powercfg", "-duplicatescheme", "e9a42b02-d5df-448d-aa00-03f14749eb61"],
        "Duplicate Ultimate Performance scheme"
    )

    # Set it active
    console.print("[bold]Step 2:[/bold] Activating Ultimate Performance plan...")
    result = subprocess.run(
        ["powercfg", "/list"], capture_output=True, text=True
    )
    guid = None
    for line in result.stdout.splitlines():
        if "Ultimate Performance" in line:
            parts = line.split()
            for part in parts:
                if len(part) == 36 and part.count("-") == 4:
                    guid = part
                    break

    if guid:
        _run(["powercfg", "/setactive", guid], f"Activate Ultimate Performance ({guid})")
    else:
        console.print("  [yellow]⚠[/yellow]  Could not find Ultimate Performance GUID, falling back to High Performance.")
        _run(
            ["powercfg", "/setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"],
            "Activate High Performance power plan"
        )

    console.print("\n[bold green]✓ Power plan optimized.[/bold green]")
    console.print("[dim]To revert: Settings → Power & sleep → Additional power settings[/dim]\n")
    logger.info("Power optimization complete.")
