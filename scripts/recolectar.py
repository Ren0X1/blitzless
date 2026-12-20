"""Recolecta partidas de Challenger/Grandmaster con la API oficial de Riot y calcula
la build mas usada (objetos, botas, runas y hechizos) de cada campeon y rol.

Uso:  python recolectar.py [partidas] [--region=euw1] [--solo-calcular]
La clave se lee de RIOT_API_KEY o se pide por pantalla (https://developer.riotgames.com).
Se puede cortar y volver a lanzar: lo ya descargado se guarda en datos/.
"""
import collections, json, os, sys, time
import requests
from lcu import RAIZ, BUILDS

REGIONES = {"euw1": "europe", "eun1": "europe", "tr1": "europe", "ru": "europe",
            "na1": "americas", "br1": "americas", "la1": "americas", "la2": "americas",
            "kr": "asia", "jp1": "asia", "oc1": "sea", "sg2": "sea", "tw2": "sea", "vn2": "sea"}
_arg = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
REGION = _arg.get("--region", os.environ.get("RIOT_REGION", "euw1")).lower()
if REGION not in REGIONES:
    sys.exit(f"Region desconocida: {REGION}. Usa una de: {', '.join(REGIONES)}")
_nums = [a for a in sys.argv[1:] if a.isdigit()]
OBJETIVO = int(_nums[0]) if _nums else 2500
DIAS = 14
PLAT = f"https://{REGION}.api.riotgames.com"
REG = f"https://{REGIONES[REGION]}.api.riotgames.com"
DIR = RAIZ / "datos"
DIR.mkdir(exist_ok=True)
F_IDS = DIR / f"match_ids_{REGION}.json"
F_PART = DIR / "partidas.jsonl"
F_HECHAS = DIR / "hechas.txt"

ses = requests.Session()
_t = collections.deque()


def clave():
    if "X-Riot-Token" not in ses.headers:
        k = os.environ.get("RIOT_API_KEY", "").strip() or input("Pega tu clave de Riot (RGAPI-...): ").strip()
        if not k.startswith("RGAPI-"):
            sys.exit("Eso no parece una clave de Riot. Sacala en https://developer.riotgames.com")
        ses.headers["X-Riot-Token"] = k


def api(url, **params):
    """GET respetando los limites de la clave de desarrollo (20/1 s, 100/2 min)."""
    clave()
    while True:
        now = time.time()
        while _t and now - _t[0] > 121:
            _t.popleft()
        if len(_t) >= 98:
            time.sleep(121 - (now - _t[0]) + 0.1)
            continue
        if len([x for x in _t if now - x < 1.05]) >= 19:
            time.sleep(0.1)
            continue
        _t.append(time.time())
        r = ses.get(url, params=params, timeout=20)
        if r.status_code == 429:
            time.sleep(int(r.headers.get("Retry-After", 10)) + 1)
            continue
        if r.status_code in (500, 502, 503, 504):
            time.sleep(5)
            continue
        if r.status_code in (401, 403):
            sys.exit("La clave no vale o ha caducado (duran 24 h). Genera otra en developer.riotgames.com.")
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.json()


def registro(q, ver):
    """Lo que guardamos de cada jugador de una partida."""
    st = q["perks"]["styles"]
    return json.dumps({
        "v": ver, "c": q["championId"], "pos": q.get("teamPosition") or "", "w": q["win"],
        # roleBoundItem: casilla aparte donde van, por ejemplo, las botas de los ADC
        "it": [q[f"item{k}"] for k in range(6)] + [q.get("roleBoundItem", 0)],
        "sp": sorted([q["summoner1Id"], q["summoner2Id"]]),
        "ps": st[0]["style"], "ss": st[1]["style"],
        "pp": [s["perk"] for s in st[0]["selections"]],
        "sp2": [s["perk"] for s in st[1]["selections"]],
        "st": [q["perks"]["statPerks"][k] for k in ("offense", "flex", "defense")],
    }) + "\n"


def jugadores(ligas=("challengerleagues", "grandmasterleagues")):
    puuids = []
    for liga in ligas:
        d = api(f"{PLAT}/lol/league/v4/{liga}/by-queue/RANKED_SOLO_5x5")
        for e in sorted(d["entries"], key=lambda e: -e["leaguePoints"]):
            if e.get("puuid"):
                puuids.append(e["puuid"])
            elif e.get("summonerId"):
                s = api(f"{PLAT}/lol/summoner/v4/summoners/{e['summonerId']}")
                if s:
                    puuids.append(s["puuid"])
    return puuids


def ids_partidas():
    if F_IDS.exists():
        ids = json.loads(F_IDS.read_text())
        if len(ids) >= OBJETIVO:
            return ids
    ids, vistos = [], set()
    desde = int(time.time()) - DIAS * 86400
    ps = jugadores()
    print(f"{len(ps)} jugadores Challenger/GM en {REGION}")
    for i, p in enumerate(ps):
        for m in api(f"{REG}/lol/match/v5/matches/by-puuid/{p}/ids", queue=420, count=20, startTime=desde) or []:
            if m not in vistos:
                vistos.add(m); ids.append(m)
        if i % 20 == 0:
            print(f"  jugadores {i+1}/{len(ps)} -> {len(ids)} partidas unicas", flush=True)
        if len(ids) >= OBJETIVO:
            break
    F_IDS.write_text(json.dumps(ids))
    return ids


def descargar(ids):
    hechas = set(F_HECHAS.read_text().split()) if F_HECHAS.exists() else set()
    faltan = [m for m in ids if m not in hechas]
    print(f"Partidas: {len(hechas)} ya bajadas, faltan {len(faltan)} (~{len(faltan)*1.25/60:.0f} min)")
    with open(F_PART, "a", encoding="utf-8") as fp, open(F_HECHAS, "a") as fh:
        for i, m in enumerate(faltan):
            d = api(f"{REG}/lol/match/v5/matches/{m}")
            if d and d["info"].get("queueId") == 420 and d["info"]["gameDuration"] > 900:
                ver = ".".join(d["info"]["gameVersion"].split(".")[:2])
                for q in d["info"]["participants"]:
                    fp.write(registro(q, ver))
            fh.write(m + "\n"); fp.flush(); fh.flush()
            if i % 50 == 0:
                print(f"  {i+1}/{len(faltan)}", flush=True)


def top(cnt, n=1):
    return [k for k, _ in cnt.most_common(n)]


def calcular():
    ver = requests.get("https://ddragon.leagueoflegends.com/api/versions.json", timeout=20).json()[0]
    cdn = f"https://ddragon.leagueoflegends.com/cdn/{ver}/data/es_ES"
    champs = {int(c["key"]): c["name"] for c in requests.get(f"{cdn}/champion.json", timeout=20).json()["data"].values()}
    items = requests.get(f"{cdn}/item.json", timeout=20).json()["data"]

    def tipo(i):
        d = items.get(str(i))
        if not d or not d.get("maps", {}).get("11") or not d["gold"].get("purchasable", True):
            return None
        tags = set(d.get("tags", []))
        if "Boots" in tags and d.get("from"):
            return "botas"
        if tags & {"Consumable", "Trinket"} or d.get("into") or d["gold"]["total"] < 1000:
            return None
        return "core"

    datos = collections.defaultdict(list)
    for linea in open(F_PART, encoding="utf-8"):
        p = json.loads(linea)
        datos[p["c"]].append(p)

    builds = {}
    for c, ps in datos.items():
        roles = collections.Counter(p["pos"] for p in ps if p["pos"])
        validos = {rol for rol, n in roles.items() if n >= 5 and n / len(ps) >= 0.2}
        if not validos and roles and roles.most_common(1)[0][1] >= 3:
            validos = {roles.most_common(1)[0][0]}  # campeon raro: al menos su rol principal
        for rol, n in roles.items():
            if rol not in validos:
                continue
            g = [p for p in ps if p["pos"] == rol]
            core, botas = collections.Counter(), collections.Counter()
            for p in g:
                for i in set(p["it"]):
                    t = tipo(i)
                    if t == "core": core[i] += 1
                    elif t == "botas": botas[i] += 1
            key = collections.Counter((p["ps"], p["pp"][0]) for p in g).most_common(1)[0][0]
            gk = [p for p in g if (p["ps"], p["pp"][0]) == key]
            ss = top(collections.Counter(p["ss"] for p in gk))[0]
            gs = [p for p in gk if p["ss"] == ss] or gk
            runas = [key[1]] + [top(collections.Counter(p["pp"][k] for p in gk))[0] for k in (1, 2, 3)]
            runas += list(top(collections.Counter(tuple(sorted(p["sp2"])) for p in gs))[0])
            runas += [top(collections.Counter(p["st"][k] for p in gk))[0] for k in range(3)]
            orden = top(core, 9)
            builds.setdefault(str(c), {"nombre": champs.get(c, str(c)), "roles": {}})["roles"][rol] = {
                "partidas": n, "winrate": round(100 * sum(p["w"] for p in g) / n, 1),
                "core": orden[:3], "situacionales": orden[3:], "botas": top(botas, 2),
                "hechizos": list(top(collections.Counter(tuple(p["sp"]) for p in g))[0]),
                "estilo": key[0], "subestilo": ss, "runas": runas,
            }
    total = sum(1 for _ in open(F_HECHAS)) if F_HECHAS.exists() else 0
    BUILDS.write_text(json.dumps({
        "parche": ver, "region": REGION, "partidas": total, "fecha": time.strftime("%Y-%m-%d"),
        "builds": builds}, ensure_ascii=False, indent=1), encoding="utf-8")
    sin = sorted(n for k, n in champs.items() if str(k) not in builds)
    print(f"\nbuilds.json: {len(builds)} campeones con build."
          + (f" Sin datos suficientes ({len(sin)}): {', '.join(sin)}" if sin else ""))


if __name__ == "__main__":
    if "--solo-calcular" not in sys.argv:
        descargar(ids_partidas())
    calcular()
