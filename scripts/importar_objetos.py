"""Escribe un set de objetos por campeon y rol como archivo local del juego:
  <LoL>/Game/Config/Champions/<Campeon>/Recommended/auto_<rol>.json
Salen en la tienda in-game. No toca tu cuenta ni tus sets propios.
(Por la API del cliente no caben: el cliente limita cada envio a ~64 KB.)
Uso: python importar_objetos.py        (o --borrar para quitar todos los auto_*)
"""
import json, sys
import requests
from lcu import lol_dir, builds, PREFIJO, ROL_ES

BASE = lol_dir() / "Game" / "Config" / "Champions"
if not (lol_dir() / "Game").exists():
    sys.exit(f"No encuentro League of Legends en {lol_dir()}. Pon la ruta en la variable LOL_PATH.")

borrados = 0
for f in BASE.glob("*/Recommended/auto_*.json"):
    f.unlink(); borrados += 1
if "--borrar" in sys.argv:
    sys.exit(f"Borrados {borrados} sets {PREFIJO}.")

b = builds()
cdn = f"https://ddragon.leagueoflegends.com/cdn/{b['parche']}/data/es_ES/champion.json"
alias = {c["key"]: c["id"] for c in requests.get(cdn, timeout=20).json()["data"].values()}


def bloque(nombre, ids):
    return {"type": nombre, "items": [{"id": str(i), "count": 1} for i in ids]}


n = 0
for cid, info in b["builds"].items():
    if cid not in alias:
        continue
    for rol, r in info["roles"].items():
        bloques = [bloque(f"Core ({r['winrate']}% WR, {r['partidas']} partidas)", r["core"])]
        if r["botas"]:
            bloques.append(bloque("Botas", r["botas"]))
        if r["situacionales"]:
            bloques.append(bloque("Situacionales", r["situacionales"]))
        bloques.append(bloque("Consumibles", [2003, 2055, 3340, 3364]))
        dest = BASE / alias[cid] / "Recommended"
        dest.mkdir(parents=True, exist_ok=True)
        (dest / f"auto_{rol.lower()}.json").write_text(json.dumps({
            "title": f"{PREFIJO} {info['nombre']} {ROL_ES.get(rol, rol)} ({b['parche']})",
            "type": "custom", "map": "SR", "mode": "any", "priority": False,
            "sortrank": 0, "blocks": bloques,
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        n += 1
print(f"Hecho: {n} sets {PREFIJO} escritos en {BASE} (borrados {borrados} anteriores).")
