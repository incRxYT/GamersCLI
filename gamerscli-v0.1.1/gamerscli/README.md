# 🎮 GamersCLI

> Safe, simple gaming setup for Windows — right from your terminal.

GamersCLI is a command-line tool that helps you install apps, optimize Windows for gaming, manage mod loaders, and clean up your system — all without hidden background changes or shady registry hacks.

---

## ⚡ Quick Install

```bash
pip install gamerscli
```

Or clone and install locally:

```bash
git clone https://github.com/your-org/gamerscli
cd gamerscli
pip install -e .
```

---

## 🚀 Usage

```
gamerscli <command> <subcommand> [options]
```

### 📦 Install Apps

```bash
gamerscli install steam
gamerscli install discord
gamerscli install minecraft-launcher
gamerscli install vscode
gamerscli install --list          # Show all installable apps
gamerscli install steam --force   # Force reinstall
```

### ⚡ Optimize Windows

```bash
gamerscli optimize gaming    # Game Mode + power plan + GPU scheduling (with confirm)
gamerscli optimize network   # Flush DNS + reset network stack
gamerscli optimize power     # Set Ultimate Performance power plan
```

### 🧩 Mod Loaders

```bash
gamerscli mods install fabric
gamerscli mods install forge
gamerscli mods list
```

### 🧹 System Maintenance

```bash
gamerscli system cleanup      # Clear temp files
gamerscli system temp-clear   # Same as cleanup
gamerscli system health       # Show OS, RAM, disk, running game apps
```

### ℹ️ Info

```bash
gamerscli info
gamerscli version
```

---

## 🛡️ Safety Rules

GamersCLI follows strict safety rules:

- ✅ Only installs via **winget** or **official trusted URLs**
- ✅ Always prints what it's doing before doing it
- ✅ All optimizations are **reversible**
- ✅ Risky tweaks require **explicit confirmation**
- ❌ Never silently edits the registry
- ❌ Never deletes system files
- ❌ Never disables Windows Defender

---

## 📋 Requirements

- Windows 10 / 11
- Python 3.11+
- [winget](https://learn.microsoft.com/en-us/windows/package-manager/winget/) (pre-installed on Windows 11)
- Java 17+ (for mod loader installs only)

---

## 📁 Project Structure

```
gamerscli/
  main.py              # Entry point
  cli.py               # All CLI commands (Typer)
  core/
    installer.py       # App installs via winget
    optimizer.py       # Windows gaming tweaks
    mods.py            # Mod loader downloads
    system.py          # Temp cleanup + health check
  utils/
    downloader.py      # Safe file downloads
    logger.py          # File + console logging
```

---

## 📝 License

MIT
