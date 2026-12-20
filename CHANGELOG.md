# Changelog

Formato de versión: `MAJOR.FEATURE.MINOR.fFIX`. La release la publica el workflow en cada push a `main`.

## [1.0.0.f0]

### ✨ Primera versión
- 🛒 **Sets de objetos** para cada campeón y rol (core con winrate, botas, situacionales y consumibles), escritos como archivos locales del juego: salen en la tienda in-game como `[RNX] Campeón Rol`.
- 🔮 **Runas automáticas**: al elegir campeón crea la página `[RNX]` de su build. Solo mientras la ventana está abierta.
- 📊 **Builds de alto elo** sacadas de la API oficial de Riot (Challenger/GM, últimos 14 días, por región).
- 👢 Botas de ADC leídas de la casilla `roleBoundItem` (en el parche 16.x van fuera de las 6 casillas normales).
- 🐏 `reforzar.py` para campeones poco jugados: busca mains por maestría y baja sus partidas.
- 📍 Detecta la carpeta de LoL sola (`product_settings.yaml` del Riot Client) o con `LOL_PATH`.
