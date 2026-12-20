# 🛡️ blitzless

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white) ![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D4?style=flat-square&logo=windows&logoColor=white) ![League of Legends](https://img.shields.io/badge/League%20of%20Legends-item%20sets%20%2B%20runes-C89B3C?style=flat-square&logo=riotgames&logoColor=white) ![Riot API](https://img.shields.io/badge/Riot%20API-match--v5-D32936?style=flat-square&logo=riotgames&logoColor=white) ![Challenger](https://img.shields.io/badge/data-Challenger%20%2F%20GM-8E44AD?style=flat-square) ![No overlay](https://img.shields.io/badge/overlay-none-5FD68A?style=flat-square)

> **Want Blitz's builds without Blitz?** blitzless puts **high-elo builds for every champion** straight into League of Legends — item sets in the in-game shop and automatic rune pages — with **no overlay, no ads, no account and nothing running in the background**. 🎮

The builds come from the **official Riot API**: thousands of recent **Challenger and Grandmaster** ranked games, crunched into the most-used core items, boots, situational items, runes and summoner spells for each champion **and each role**. Everything lives in a few small Python scripts you can read in five minutes. ⚡

---

## ⚡ Quick start

1. ⬇️ Go to [**Releases**](https://github.com/Ren0X1/blitzless/releases/latest) and download **`blitzless-v<version>.zip`**. Unzip it anywhere.
2. 🐍 Install [**Python 3**](https://www.python.org/downloads/) if you don't have it (tick *Add python.exe to PATH*).
3. 🛒 Double-click **`Importar builds.bat`**. Done: open the shop in any game and pick the `[RNX]` set.
4. 🔮 *(Optional)* Before queueing, double-click **`Runas automaticas.bat`** and leave it open: your rune page is set the moment you pick a champion.

The release already ships with a fresh `builds.json`, so you **don't need a Riot API key** to use it. You only need one to [regenerate the builds yourself](#-updating-the-builds).

> 💡 Your League folder is found automatically (the Riot Client writes it in `C:\ProgramData\Riot Games\Metadata`). If it isn't, set the `LOL_PATH` environment variable to your `...\Riot Games\League of Legends` folder.

---

## 🧰 What's inside

| File | What it does |
|------|--------------|
| 🛒 **`Importar builds.bat`** | Writes one item set per champion and role into `League of Legends\Game\Config\Champions\<Champion>\Recommended\auto_<role>.json`. Old `[RNX]` sets are replaced, **yours are never touched** |
| 🔮 **`Runas automaticas.bat`** | Watches champion select through the local client API. When you pick (or hover) a champion it creates the `[RNX] Champion Role` rune page and selects it. Close the window and it's gone |
| 🔄 **`Actualizar builds.bat`** | Downloads ~2500 recent Challenger/GM games of your region with your Riot API key, recalculates `builds.json` and imports it |
| 📊 **`builds.json`** | The builds themselves: patch, region, sample size and, per champion and role, games, winrate, core, boots, situational items, spells and the 9 rune IDs |
| 🐍 **`scripts/`** | `recolectar.py` (Riot API → builds), `importar_objetos.py` (item sets), `runas_auto.py` (runes), `reforzar.py` (more games for rare champions), `lcu.py` (paths + client connection) |

---

## 🛒 In game

1. Press **P** to open the shop.
2. In the **recommended** page, open the **item set dropdown** at the top and choose **`[RNX] Champion Role (patch)`**. The shop remembers it for that champion.
3. Each set has four rows:

| Block | Contents |
|-------|----------|
| **Core (53.1% WR, 356 partidas)** | The 3 most-built finished items, in order, with the winrate and number of games behind them |
| **Botas** | The two most-used boots |
| **Situacionales** | The next most-built items, to adapt to the game (armor, magic resist, anti-heal…) |
| **Consumibles** | Potions and wards |

---

## 🔮 Automatic runes

The client only lets you keep a handful of rune pages, so storing 170 of them is impossible. `runas_auto.py` does it on the fly instead:

- 🎯 Uses your **assigned position** in ranked/draft; in blind or off-role picks it falls back to the champion's main role.
- ♻️ **Reuses one single page**: the previous `[RNX]` page is deleted before the new one is created, so you never run out of slots.
- 🚫 It never deletes or edits pages that don't start with `[RNX]`.
- 🔌 If the client closes it waits for it to come back. `Ctrl+C` or closing the window stops it.

---

## 🔄 Updating the builds

Builds go stale with every patch. To regenerate them:

1. 🔑 Get a free **Development API Key** at [developer.riotgames.com](https://developer.riotgames.com) (log in with your Riot account; it lasts 24 h).
2. ▶️ Run **`Actualizar builds.bat`**, paste the key and your region (`euw1`, `eun1`, `na1`, `kr`, `la1`, `la2`, `br1`…).
3. ⏳ Wait **about an hour**: the dev key allows 100 requests every 2 minutes. It can be stopped and resumed — downloaded games are cached in `datos/`.

Champions with fewer than 5 games in a role are left out. To fill a gap, look for that champion's mains:

```bat
set RIOT_API_KEY=RGAPI-...
python scripts\reforzar.py 33 30          :: champion id 33 (Rammus), aim for 30 games
python scripts\recolectar.py --solo-calcular
python scripts\importar_objetos.py
```

`reforzar.py` checks the champion mastery of Master+ players, keeps those who played it in the last 14 days and downloads their recent ranked games.

---

## 🧯 Troubleshooting

- **"El cliente de LoL no esta abierto"** — open the League client and log in; the scripts read its `lockfile`.
- **"No encuentro League of Legends en …"** — set `LOL_PATH` to your `...\Riot Games\League of Legends` folder.
- **Sets don't show up in the shop** — run `Importar builds.bat` again *after* the game has patched (patches can reset `Game\Config`), then restart the game.
- **"No queda hueco para paginas de runas"** — every slot is used by your own pages; delete one.
- **"La clave no vale o ha caducado"** — dev keys last 24 h and take a minute or two to activate after you generate them.

---

## 🧹 Undoing it

```bat
python scripts\importar_objetos.py --borrar
```

That deletes every `auto_*.json` set. The `[RNX]` rune page can be deleted from the client like any other. Nothing else is installed: delete the folder and it's gone.

---

> ⚖️ blitzless isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
>
> 🛠️ **blitzless** by [Ren0X1](https://github.com/Ren0X1).
