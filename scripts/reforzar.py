"""Mas partidas para un campeon poco jugado: busca jugadores Master+ que lo hayan
jugado hace poco (por maestria) y baja sus partidas clasificatorias recientes.
Uso: python reforzar.py <championId> [partidas]   p. ej.  python reforzar.py 33 30
Despues: python recolectar.py --solo-calcular  y  python importar_objetos.py
"""
import sys, time
import recolectar as r

CID = int(sys.argv[1])
OBJ = int(next((a for a in sys.argv[2:] if a.isdigit()), 30))
desde_ms = (time.time() - r.DIAS * 86400) * 1000
hechas = set(r.F_HECHAS.read_text().split()) if r.F_HECHAS.exists() else set()

puuids = r.jugadores(("challengerleagues", "grandmasterleagues", "masterleagues"))
print(f"{len(puuids)} jugadores Master+; buscando quien juega el campeon {CID}...")

conseguidas = 0
with open(r.F_PART, "a", encoding="utf-8") as fp, open(r.F_HECHAS, "a") as fh:
    for i, p in enumerate(puuids):
        if i % 100 == 0:
            print(f"  revisados {i}, partidas nuevas: {conseguidas}", flush=True)
        m = r.api(f"{r.PLAT}/lol/champion-mastery/v4/champion-masteries/by-puuid/{p}/by-champion/{CID}")
        if not m or m.get("lastPlayTime", 0) < desde_ms or m.get("championPoints", 0) < 50000:
            continue
        for mid in r.api(f"{r.REG}/lol/match/v5/matches/by-puuid/{p}/ids",
                         queue=420, count=30, startTime=int(desde_ms / 1000)) or []:
            if mid in hechas:
                continue
            d = r.api(f"{r.REG}/lol/match/v5/matches/{mid}")
            hechas.add(mid)
            if not d or d["info"]["gameDuration"] <= 900:
                continue
            ver = ".".join(d["info"]["gameVersion"].split(".")[:2])
            for q in d["info"]["participants"]:
                fp.write(r.registro(q, ver))
                if q["puuid"] == p and q["championId"] == CID:
                    conseguidas += 1
            fh.write(mid + "\n"); fp.flush(); fh.flush()
        print(f"  jugador {i}: {m['championPoints']} pts -> {conseguidas} partidas del campeon", flush=True)
        if conseguidas >= OBJ:
            break
print(f"Total partidas nuevas del campeon {CID}: {conseguidas}")
