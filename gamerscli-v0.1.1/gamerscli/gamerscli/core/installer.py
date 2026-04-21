"""
GamersCLI - Installer Module
Handles app installs via winget (preferred) or direct download fallback.
All direct download URLs are official, hardcoded, and trusted.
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

# ─── App Registry ─────────────────────────────────────────────────────────────
# Each app can have:
#   winget_id  → install via winget (preferred, no download needed)
#   direct_url → fallback: download installer from official source and run it
#   filename   → local filename for the downloaded installer
#
# Safety rule: direct_url must be an official domain. No third-party mirrors.

KNOWN_APPS: dict[str, dict] = {
    "steam": {
        "label": "Steam",
        "winget_id": "Valve.Steam",
        "direct_url": "https://cdn.fastly.steamstatic.com/client/installer/SteamSetup.exe",
        "filename": "SteamSetup.exe",
        "source_note": "cdn.fastly.steamstatic.com (official Valve CDN)",
    },
    "discord": {
        "label": "Discord",
        "winget_id": "Discord.Discord",
        "direct_url": "https://discord.com/api/downloads/distributions/app/installers/latest?channel=stable&platform=win&arch=x64",
        "filename": "DiscordSetup.exe",
        "source_note": "discord.com (official)",
    },
    "minecraft-launcher": {
        "label": "Minecraft Launcher",
        "winget_id": "Mojang.MinecraftLauncher",
        "direct_url": None,
        "filename": None,
        "source_note": "winget only",
    },
    "vscode": {
        "label": "Visual Studio Code",
        "winget_id": "Microsoft.VisualStudioCode",
        "direct_url": None,
        "filename": None,
        "source_note": "winget only",
    },
    "obs": {
        "label": "OBS Studio",
        "winget_id": "OBSProject.OBSStudio",
        "direct_url": None,
        "filename": None,
        "source_note": "winget only",
    },
    "7zip": {
        "label": "7-Zip",
        "winget_id": "7zip.7zip",
        "direct_url": None,
        "filename": None,
        "source_note": "winget only",
    },
    "nvidia-app": {
        "label": "NVIDIA App",
        "winget_id": "Nvidia.NVIDIAapp",
        "direct_url": "https://us.download.nvidia.com/nvapp/client/11.0.7.237/NVIDIA_app_v11.0.7.237.exe",
        "filename": "NVIDIA_app_setup.exe",
        "source_note": "us.download.nvidia.com (official NVIDIA)",
    },
    "itch": {
        "label": "itch.io App",
        "winget_id": None,
        "direct_url": "https://itch.io/app/download",
        "filename": "itchio-setup.exe",
        "source_note": "itch.io (official)",
    },
    "battlenet": {
        "label": "Battle.net",
        "winget_id": "Blizzard.BattleNet",
        "direct_url": "https://download.battle.net/?product=bnetdesk",
        "filename": "Battle.net-Setup.exe",
        "source_note": "download.battle.net (official Blizzard)",
    },
    "osu": {
        "label": "osu!",
        "winget_id": "ppy.osu",
        "direct_url": "https://github.com/ppy/osu/releases/latest/download/install.exe",
        "filename": "osu-install.exe",
        "source_note": "github.com/ppy/osu (official GitHub release)",
    },
    "vlc": {
        "label": "VLC Media Player",
        "winget_id": "VideoLAN.VLC",
        "direct_url": None,
        "filename": None,
        "source_note": "winget only",
    },
}

# Trusted domains for direct downloads (enforced in downloader.py too)
_EXTRA_TRUSTED = [
    "cdn.fastly.steamstatic.com",
    "discord.com",
    "us.download.nvidia.com",
    "itch.io",
    "download.battle.net",
]


def list_apps() -> None:
    table = Table(title="Installable Apps", show_header=True, header_style="bold cyan")
    table.add_column("Command", style="green")
    table.add_column("App", style="bold")
    table.add_column("Method", style="dim")

    for key, info in KNOWN_APPS.items():
        method = "winget" if info.get("winget_id") else "direct download"
        if info.get("winget_id") and info.get("direct_url"):
            method = "winget (+ direct fallback)"
        table.add_row(f"gamerscli install {key}", info["label"], method)

    console.print()
    console.print(table)
    console.print()


def _install_via_winget(label: str, winget_id: str, force: bool) -> bool:
    """Try winget install. Returns True on success."""
    console.print(f"[bold]Installing {label} via winget...[/bold]")
    logger.info(f"winget install: {label} ({winget_id}), force={force}")

    cmd = [
        "winget", "install",
        "--id", winget_id,
        "--accept-package-agreements",
        "--accept-source-agreements",
    ]
    if force:
        cmd.append("--force")

    console.print(f"[dim]Running: {' '.join(cmd)}[/dim]\n")

    try:
        result = subprocess.run(cmd, check=True)
        if result.returncode == 0:
            console.print(f"\n[bold green]✓ {label} installed successfully via winget.[/bold green]\n")
            logger.info(f"{label} installed via winget.")
            return True
        else:
            logger.error(f"winget exited with code {result.returncode} for {label}")
            return False
    except FileNotFoundError:
        console.print("[yellow]⚠[/yellow]  winget not found — falling back to direct download.")
        logger.warning("winget not found, attempting direct download fallback.")
        return False
    except subprocess.CalledProcessError as e:
        console.print(f"[yellow]⚠[/yellow]  winget failed ({e}) — falling back to direct download.")
        logger.warning(f"winget failed for {label}: {e}")
        return False


def _install_via_direct(label: str, url: str, filename: str, source_note: str) -> None:
    """Download installer from official URL and launch it."""
    console.print(f"\n[bold]Downloading {label} installer...[/bold]")
    console.print(f"[dim]Source: {source_note}[/dim]")
    console.print(f"[dim]URL: {url}[/dim]\n")
    logger.info(f"Direct download install: {label} from {url}")

    dest = Path(tempfile.gettempdir()) / "GamersCLI" / filename
    dest.parent.mkdir(parents=True, exist_ok=True)

    try:
        download_file(url, dest, label=f"Downloading {label}")
        console.print(f"\n[green]✓[/green] Downloaded to: [dim]{dest}[/dim]")
        console.print(f"[bold]Launching {label} installer...[/bold]\n")
        logger.info(f"Launching installer: {dest}")
        subprocess.Popen([str(dest)])
        console.print(f"[bold green]✓ {label} installer launched.[/bold green]")
        console.print("[dim]Complete the installation in the window that just opened.[/dim]\n")
    except ValueError as e:
        console.print(f"\n[red]✗ Security block:[/red] {e}\n")
        logger.error(f"Security block for {label}: {e}")
    except RuntimeError as e:
        console.print(f"\n[red]✗ Download failed:[/red] {e}\n")
        logger.error(f"Download error for {label}: {e}")


def install_app(app_name: str, force: bool = False) -> None:
    app_name = app_name.lower().strip()

    if app_name not in KNOWN_APPS:
        console.print(f"\n[red]✗ Unknown app:[/red] '{app_name}'")
        console.print("[dim]Run [bold]gamerscli install --list[/bold] to see available apps.[/dim]\n")
        logger.warning(f"Install attempted for unknown app: {app_name}")
        return

    info = KNOWN_APPS[app_name]
    label = info["label"]
    winget_id = info.get("winget_id")
    direct_url = info.get("direct_url")
    filename = info.get("filename")
    source_note = info.get("source_note", "official source")

    console.print(f"\n[bold cyan]→ {label}[/bold cyan]")

    # Strategy: try winget first, fall back to direct download
    if winget_id:
        success = _install_via_winget(label, winget_id, force)
        if success:
            return
        # winget failed — fall through to direct if available
        if not direct_url:
            console.print(f"[red]✗ No direct download fallback available for {label}.[/red]\n")
            return

    if direct_url and filename:
        _install_via_direct(label, direct_url, filename, source_note)
    else:
        console.print(f"[red]✗ No install method available for {label}.[/red]\n")
        logger.error(f"No install method for {app_name}")
