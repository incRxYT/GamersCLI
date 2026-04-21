"""
GamersCLI - Downloader Utility
Handles safe file downloads from trusted sources.
"""

import requests
from pathlib import Path
from rich.progress import Progress, SpinnerColumn, BarColumn, DownloadColumn, TextColumn
from gamerscli.utils.logger import logger


# Trusted base URLs — only these are allowed for direct downloads
TRUSTED_DOMAINS = [
    # GitHub
    "github.com",
    "objects.githubusercontent.com",
    "raw.githubusercontent.com",
    # Minecraft modding
    "maven.fabricmc.net",
    "maven.minecraftforge.net",
    "files.minecraftforge.net",
    # App direct downloads
    "cdn.fastly.steamstatic.com",   # Steam
    "discord.com",                   # Discord
    "us.download.nvidia.com",        # NVIDIA App
    "itch.io",                       # itch.io
    "download.battle.net",           # Battle.net
]


def _is_trusted(url: str) -> bool:
    return any(domain in url for domain in TRUSTED_DOMAINS)


def download_file(url: str, dest: Path, label: str = "Downloading") -> bool:
    """
    Download a file from a trusted URL with a progress bar.
    Returns True on success, False on failure.
    """
    if not _is_trusted(url):
        logger.error(f"Blocked download from untrusted URL: {url}")
        raise ValueError(f"[red]Blocked:[/red] '{url}' is not a trusted download source.")

    logger.info(f"Downloading: {url} → {dest}")

    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        total = int(response.headers.get("content-length", 0))

        with Progress(
            SpinnerColumn(),
            TextColumn(f"[cyan]{label}"),
            BarColumn(),
            DownloadColumn(),
            transient=True,
        ) as progress:
            task = progress.add_task(label, total=total or None)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with open(dest, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    progress.advance(task, len(chunk))

        logger.info(f"Download complete: {dest}")
        return True

    except requests.RequestException as e:
        logger.error(f"Download failed: {e}")
        raise RuntimeError(f"Download failed: {e}")
