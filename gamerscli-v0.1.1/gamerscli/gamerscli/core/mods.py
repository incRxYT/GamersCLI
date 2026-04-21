"""
GamersCLI - Mods Module
Installs Fabric and Forge Minecraft mod loaders.
Uses only official/trusted download sources.
"""

import subprocess
import tempfile
import os
from pathlib import Path
from rich.console import Console
from rich.table import Table
from gamerscli.utils.logger import logger
from gamerscli.utils.downloader import download_file

console = Console()


# Trusted installer URLs — pinned to stable releases
MOD_LOADERS: dict[str, dict] = {
    "fabric": {
        "label": "Fabric Mod Loader",
        "description": "Lightweight, fast Minecraft modding framework",
        "installer_url": "https://maven.fabricmc.net/net/fabricmc/fabric-installer/1.0.1/fabric-installer-1.0.1.jar",
        "filename": "fabric-installer.jar",
        "run_cmd": ["java", "-jar"],
        "note": "Requires Java 17+. Opens the Fabric installer GUI.",
    },
    "forge": {
        "label": "Minecraft Forge",
        "description": "The classic, widely-used Minecraft mod loader",
        "installer_url": "https://files.minecraftforge.net/net/minecraftforge/forge/1.20.1-47.3.0/forge-1.20.1-47.3.0-installer.jar",
        "filename": "forge-installer.jar",
        "run_cmd": ["java", "-jar"],
        "note": "Requires Java 17+. Opens the Forge installer GUI.",
    },
}


def list_mods() -> None:
    table = Table(title="Available Mod Loaders", show_header=True, header_style="bold cyan")
    table.add_column("Command", style="green")
    table.add_column("Name", style="bold")
    table.add_column("Description")
    table.add_column("Note", style="dim")

    for key, info in MOD_LOADERS.items():
        table.add_row(
            f"gamerscli mods install {key}",
            info["label"],
            info["description"],
            info["note"],
        )

    console.print()
    console.print(table)
    console.print()


def install_mod_loader(loader_name: str) -> None:
    loader_name = loader_name.lower().strip()

    if loader_name not in MOD_LOADERS:
        console.print(f"\n[red]✗ Unknown mod loader:[/red] '{loader_name}'")
        console.print("[dim]Run [bold]gamerscli mods list[/bold] to see available loaders.[/dim]\n")
        logger.warning(f"Unknown mod loader requested: {loader_name}")
        return

    info = MOD_LOADERS[loader_name]
    label = info["label"]
    url = info["installer_url"]
    filename = info["filename"]

    console.print(f"\n[bold]Installing {label}...[/bold]")
    console.print(f"[dim]Source: {url}[/dim]")
    console.print(f"[yellow]ℹ[/yellow]  {info['note']}\n")
    logger.info(f"Mod loader install started: {label} from {url}")

    dest = Path(tempfile.gettempdir()) / "GamersCLI" / filename

    try:
        download_file(url, dest, label=f"Downloading {label}")
        console.print(f"\n[green]✓[/green] Downloaded to: [dim]{dest}[/dim]")
        console.print(f"\n[bold]Launching {label} installer...[/bold]\n")
        logger.info(f"Launching installer: {dest}")
        subprocess.Popen(info["run_cmd"] + [str(dest)])
        console.print(f"[bold green]✓ {label} installer launched.[/bold green]")
        console.print("[dim]Follow the on-screen instructions to complete installation.[/dim]\n")
    except ValueError as e:
        console.print(f"\n[red]✗ Security error:[/red] {e}\n")
        logger.error(f"Security block on mod install: {e}")
    except RuntimeError as e:
        console.print(f"\n[red]✗ Download failed:[/red] {e}\n")
        logger.error(f"Download error for {label}: {e}")
    except FileNotFoundError:
        console.print("\n[red]✗ Java not found.[/red] Please install Java 17+ and try again.")
        console.print("[dim]Download: https://adoptium.net[/dim]\n")
        logger.error("Java not found when launching mod installer.")
