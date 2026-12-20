"""Runas solas: mientras esta ventana este abierta, al elegir campeon en la seleccion
crea (o reemplaza) una pagina de runas "[RNX] Campeon Rol" con la build de ese campeon.
Cierra la ventana o pulsa Ctrl+C para pararlo. No se queda nada en segundo plano.
"""
import time
import requests
from lcu import conectar, builds, PREFIJO, ROL_ES

POS = {"top": "TOP", "jungle": "JUNGLE", "middle": "MIDDLE", "bottom": "BOTTOM", "utility": "UTILITY"}
b = builds()["builds"]
s = None
ultimo = None
print("Esperando a la seleccion de campeon... (Ctrl+C para salir)")


def poner(cid, pos):
    info = b.get(str(cid))
    if not info:
        print(f"  Sin build para el campeon {cid}")
        return
    roles = info["roles"]
    rol = POS.get(pos) if POS.get(pos) in roles else max(roles, key=lambda k: roles[k]["partidas"])
    r = roles[rol]
    for p in s.get(s.base + "/lol-perks/v1/pages").json():
        if p.get("name", "").startswith(PREFIJO) and p.get("isDeletable", True):
            s.delete(f"{s.base}/lol-perks/v1/pages/{p['id']}")
    inv = s.get(s.base + "/lol-perks/v1/inventory").json()
    if not inv.get("canAddCustomPage", True):
        print("  No queda hueco para paginas de runas: borra una tuya para dejar sitio.")
        return
    nombre = f"{PREFIJO} {info['nombre']} {ROL_ES.get(rol, rol)}"
    res = s.post(s.base + "/lol-perks/v1/pages", json={
        "name": nombre, "primaryStyleId": r["estilo"], "subStyleId": r["subestilo"],
        "selectedPerkIds": r["runas"], "current": True})
    print(f"  {nombre}: {'OK' if res.ok else 'error ' + res.text[:200]}")


while True:
    try:
        if s is None:
            s = conectar()
        ses = s.get(s.base + "/lol-champ-select/v1/session")
        if ses.status_code != 200:
            ultimo = None
        else:
            d = ses.json()
            yo = next((p for p in d["myTeam"] if p["cellId"] == d["localPlayerCellId"]), None)
            if yo:
                cid = yo.get("championId") or yo.get("championPickIntent")
                clave = (cid, yo.get("assignedPosition"))
                if cid and clave != ultimo:
                    ultimo = clave
                    poner(cid, yo.get("assignedPosition", ""))
        time.sleep(1)
    except (requests.ConnectionError, SystemExit):
        s = None  # cliente cerrado: esperamos a que vuelva
        time.sleep(3)
    except KeyboardInterrupt:
        break
