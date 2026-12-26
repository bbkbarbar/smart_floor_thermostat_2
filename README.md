# Smart Floor Thermostat 2

<p align="center">
  <img src="custom_components/smart_floor_thermostat_2/brand/icon.png" alt="Smart Floor Thermostat logo" width="128">
</p>

Egyéni Home Assistant integráció padlófűtés vezérléséhez, kedvező árszabású időszak alapú túlfűtéssel (`overheat`) és külső automatizmusokból szabadon állítható paraméterekkel.

Ez a projekt a [`smart_floor_thermostat`](https://github.com/bbkbarbar/smart_floor_thermostat) továbbfejlesztett, letisztult változata, amelyben a beépített éjszakai/nappali időablak-kezelés kikerült a komponensből, így a teljes időzítési és külső hőmérséklet-függő logika Home Assistant automatizmusokban tartható.

## Főbb jellemzők

* **Egyszerűsített túlfűtés (`overheat`) kezelés:** Nincs külön nappali/éjszakai mód és beépített időablak (`time.py` eltávolítva). Egyetlen `Overheating` szám-entitás szabályozza a túlfűtés mértékét.
* **Kedvező tarifa támogatás (`cheap_power_sensor`):** Normál üzemmódban (`none`) a termosztát **csak akkor** adja hozzá az `overheat` értéket a célhőmérséklethez, ha a megadott kedvező árszabású időszak jelző `on` állapotban van.
* **Boost preset (`boost`):** Tarifa-független kézi túlfűtés. Aktiválásakor a termosztát a külön állítható `Boost overheating` értékkel emeli meg a célhőmérsékletet, akkor is, ha épp nincs kedvező árszabás.
* **Állapot-helyreállítás:** A termosztát (`climate`) és a két túlfűtési érték (`number`) megőrzi az állapotát Home Assistant újraindítás után is.
* **Hiszterézis és minimális kapcsolási időköz:** Konfigurálható `cold_tolerance`, `hot_tolerance` és `min_cycle_duration` paraméterek a kazán/relé kíméléséhez.

## Működés és entitások

A komponens a következő entitásokat hozza létre:

* **`climate.<nev>`** – A fő termosztát entitás
  * Üzemmódok (`hvac_modes`): `auto`, `heat`, `off`
  * Preset módok (`preset_modes`):
    * `none` (**Normál üzem**): kedvező tarifánál `target_temp + overheat`, egyébként `target_temp`.
    * `boost` (**Boost**): mindig `target_temp + overheat_boost` (tarifától függetlenül).
  * Extra attribútumok:
    * `effective_target`: az aktuálisan érvényes, számított célhőmérséklet
    * `active_overheat`: a jelenleg aktív túlfűtés mértéke (°C)
    * `cheap_power_active`: kedvező árszabású időszak aktív-e (`true`/`false`)
* **`number.<nev>_overheating`** – Az alapértelmezett / külső automatizmusokból állítgatott túlfűtési érték (°C).
* **`number.<nev>_boost_overheating`** – A Boost módhoz használt túlfűtési érték (°C).

## Telepítés

### HACS (egyéni repóként)
1. Nyisd meg a **HACS**-t a Home Assistantban.
2. Kattints a jobb felső sarokban a három pont menüre -> **Custom repositories**.
3. Add hozzá a repót:
   * URL: `https://github.com/bbkbarbar/smart_floor_thermostat_2`
   * Kategória: `Integration`
4. Keresd meg a **Smart Floor Thermostat** integrációt, töltsd le, majd indítsd újra a Home Assistantot.

### Manuális telepítés
1. Töltsd le a repó tartalmát: `https://github.com/bbkbarbar/smart_floor_thermostat_2`
2. Másold a `custom_components/smart_floor_thermostat` mappát a Home Assistant konfigurációs könyvtárába (`/config/custom_components/`).
3. Indítsd újra a Home Assistantot.

## Beállítás

1. Lépj a **Beállítások -> Eszközök és szolgáltatások -> Integráció hozzáadása** menübe.
2. Keresd ki a **Smart Floor Thermostat** integrációt.
3. Add meg a szükséges adatokat:
   * **Termosztát neve**
   * **Hőmérséklet-szenzor** (`sensor`)
   * **Kazán kapcsoló** (`switch` vagy `input_boolean`)
   * **Kedvező árszabású időszak jelző** (`binary_sensor`, opcionális)
   * **Alapértelmezett overheating (°C)**
   * **cold_tolerance / hot_tolerance (°C)**
   * **Minimális kapcsolási időköz (mp)**
   * **Min / Max célhőmérséklet és lépésköz**

## Ajánlott használat automatizmusokkal

Mivel a komponens nem tartalmaz belső időzítést, az éjszakai csökkentést, a kinti hőmérséklet-függő hajnali visszaállítást vagy a nyaralás módot külső automatizmusokból érdemes vezérelni a `number.set_value` művelettel:

```yaml
action: number.set_value
target:
  entity_id: number.padlofutes_overheating
data:
  value: 0.3