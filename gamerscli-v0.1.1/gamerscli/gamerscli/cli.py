"""
GamersCLI - CLI Definition
All commands, subcommands, and help text defined here.
"""

import typer
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint

from gamerscli.core import installer, optimizer, mods, system

console = Console()

app = typer.Typer(
    name="gamerscli",
    help="🎮 GamersCLI — Safe, simple gaming setup for Windows.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)

# ─── Subcommand groups ────────────────────────────────────────────────────────

install_app = typer.Typer(help="📦 Install gaming apps via winget.")
optimize_app = typer.Typer(help="⚡ Apply Windows gaming optimizations.")
mods_app = typer.Typer(help="🧩 Install Minecraft mod loaders.")
system_app = typer.Typer(help="🧹 System maintenance tools.")

app.add_typer(install_app, name="install")
app.add_typer(optimize_app, name="optimize")
app.add_typer(mods_app, name="mods")
app.add_typer(system_app, name="system")


# ─── Install commands ─────────────────────────────────────────────────────────

@install_app.callback(invoke_without_command=True)
def install_callback(
    ctx: typer.Context,
    app_name: str = typer.Argument(None, help="App to install (e.g. steam, discord)"),
    force: bool = typer.Option(False, "--force", "-f", help="Force reinstall even if already installed"),
    list_apps: bool = typer.Option(False, "--list", "-l", help="List all installable apps"),
):
    """📦 Install a gaming app via winget."""
    if list_apps or (ctx.invoked_subcommand is None and app_name is None):
        installer.list_apps()
        return
    if app_name:
        installer.install_app(app_name, force=force)


# ─── Optimize commands ────────────────────────────────────────────────────────

@optimize_app.command("gaming")
def optimize_gaming():
    """⚡ Apply gaming performance tweaks (Game Mode, power plan, GPU scheduling)."""
    optimizer.optimize_gaming()


@optimize_app.command("network")
def optimize_network():
    """🌐 Flush DNS and reset network stack for cleaner connections."""
    optimizer.optimize_network()


@optimize_app.command("power")
def optimize_power():
    """🔋 Set Ultimate Performance power plan."""
    optimizer.optimize_power()


# ─── Mods commands ────────────────────────────────────────────────────────────

@mods_app.callback(invoke_without_command=True)
def mods_callback(
    ctx: typer.Context,
    loader: str = typer.Argument(None, help="Mod loader to install (fabric, forge)"),
):
    if ctx.invoked_subcommand is None and loader is None:
        mods.list_mods()


@mods_app.command("install")
def mods_install(
    loader: str = typer.Argument(..., help="Mod loader: fabric or forge"),
):
    """🧩 Download and launch a Minecraft mod loader installer."""
    mods.install_mod_loader(loader)


@mods_app.command("list")
def mods_list():
    """📋 List available mod loaders."""
    mods.list_mods()


# ─── System commands ──────────────────────────────────────────────────────────

@system_app.command("cleanup")
def system_cleanup():
    """🧹 Delete temp files from %%TEMP%% and C:\\Windows\\Temp."""
    system.cleanup()


@system_app.command("temp-clear")
def system_temp_clear():
    """🗑  Clear temporary files (alias for cleanup)."""
    system.temp_clear()


@system_app.command("health")
def system_health():
    """🖥  Show system health: OS, RAM, disk, running gaming processes."""
    system.health()


# ─── Top-level info commands ──────────────────────────────────────────────────

@app.command("info")
def info():
    """ℹ  Show GamersCLI info and available commands."""
    console.print(Panel.fit(
        "[bold cyan]GamersCLI[/bold cyan] [dim]v0.1.0[/dim]\n"
        "Safe, simple gaming setup for Windows.\n\n"
        "[bold]Commands:[/bold]\n"
        "  [green]gamerscli install[/green] [dim]<app>[/dim]        Install apps via winget\n"
        "  [green]gamerscli optimize[/green] [dim]<preset>[/dim]    Apply gaming tweaks\n"
        "  [green]gamerscli mods[/green] [dim]install <loader>[/dim] Install mod loaders\n"
        "  [green]gamerscli system[/green] [dim]<action>[/dim]      Maintenance tools\n\n"
        "[dim]Run any command with --help for details.[/dim]",
        title="🎮 GamersCLI",
        border_style="cyan",
    ))


@app.command("version")
def version():
    """📌 Show GamersCLI version."""
    console.print("[bold cyan]GamersCLI[/bold cyan] v0.1.0")
