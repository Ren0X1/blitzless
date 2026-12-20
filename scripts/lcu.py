"""Rutas y conexion a la API local del cliente de LoL (la misma que usan Blitz y compania)."""
import json, os, re
from pathlib import Path
import requests, urllib3

urllib3.disable_warnings()
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
BUILDS = RAIZ / "builds.json"
PREFIJO = "[RNX]"
ROL_ES = {"TOP": "Top", "JUNGLE": "Jungla", "MIDDLE": "Mid", "BOTTOM": "ADC", "UTILITY": "Support"}


def lol_dir():
    """Carpeta de League of Legends: LOL_PATH, o la que guarda el Riot Client, o la de por defecto."""
    if os.environ.get("LOL_PATH"):
        return Path(os.environ["LOL_PATH"])
    yaml = (Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Riot Games" / "Metadata"
            / "league_of_legends.live" / "league_of_legends.live.product_settings.yaml")
    if yaml.exists():
        m = re.search(r'product_install_full_path:\s*"([^"]+)"', yaml.read_text(encoding="utf-8", errors="ignore"))
        if m:
            return Path(m.group(1))
    return Path(r"C:\Riot Games\League of Legends")


def conectar():
    lockfile = lol_dir() / "lockfile"
    if not lockfile.exists():
        raise SystemExit("El cliente de LoL no esta abierto (no hay lockfile). Abrelo e inicia sesion.")
    _, _, port, pw, _ = lockfile.read_text().split(":")
    s = requests.Session()
    s.auth = ("riot", pw)
    s.verify = False
    s.base = f"https://127.0.0.1:{port}"
    return s


def builds():
    if not BUILDS.exists():
        raise SystemExit(f"No existe {BUILDS}. Ejecuta antes 'Actualizar builds.bat'.")
    return json.loads(BUILDS.read_text(encoding="utf-8"))
