# Smart Floor Thermostat 2

<p align="center">
  <img src="custom_components/smart_floor_thermostat_2/brand/icon.png" alt="Smart Floor Thermostat logo" width="128">
</p>

Egyéni Home Assistant integráció padlófűtés vezérléséhez, kedvező árszabású időszak alapú túlfűtéssel (`overheat`), csúszkás (`slider`) finomhangolással és külső automatizmusokból szabadon vezérelhető paraméterekkel.

Ez a projekt a [`smart_floor_thermostat`](https://github.com/bbkbarbar/smart_floor_thermostat) továbbfejlesztett, letisztult változata (`smart_floor_thermostat_2`), amelyben a beépített időablak-kezelés kikerült a komponensből, így a teljes időzítési és külső hőmérséklet-függő logika Home Assistant automatizmusokban tartható.

## Főbb jellemzők

* **Egyszerűsített túlfűtés (`overheat`) + normál érték memória:** Nincs külön nappali/éjszakai időablak (`time.py` eltávolítva).
  * Az **`Overheating`** csúszka adja meg az éppen használt túlfűtési értéket (amit az automatizmusok pl. éjszakára lejjebb vehetnek).
  * A **`Normál overheating`** csúszka tárolja a normál alapértéket, amire vissza szeretnél állni.
  * A **`Normál túlfűtés visszaállítása`** gomb egyetlen hívással átmásolja a `Normál overheating` értékét az aktuális `Overheating` értékébe.
* **Kedvező tarifa támogatás (`cheap_power_sensor`):** A termosztát **minden üzemmódban (beleértve a Boost-ot is)** csak akkor adja hozzá az aktív túlfűtési értéket a célhőmérséklethez, ha a megadott kedvező árszabású időszak jelző (`binary_sensor`) `on` állapotban van.
* **Boost preset (`boost`):** Nagyobb mértékű túlfűtés (`Boost overheating`) gyors felfűtéshez, kedvező tarifa idején.
* **Effektív célhőmérséklet szenzor:** Önálló `sensor` entitás, amely valós időben mutatja a beállított célhőmérséklet és az aktuálisan aktív túlfűtés összegét.
* **Slider (csúszka) mód és testreszabható határok:** Minden túlfűtési `number` entitás csúszkaként (`slider`) jelenik meg, a minimum és maximum szélsőértékek a `config_flow`-ban állíthatók.
* **Állapot-helyreállítás:** A termosztát (`climate`) és a túlfűtési értékek (`number`) megőrzik az állapotukat Home Assistant újraindítás után is.
* **Hiszterézis és minimális kapcsolási időköz:** Konfigurálható `cold_tolerance`, `hot_tolerance` és `min_cycle_duration` paraméterek a kazán/relé kíméléséhez.

## Működés és entitások

A komponens a következő entitásokat hozza létre:

* **`climate.<nev>`** – A fő termosztát entitás
  * Üzemmódok (`hvac_modes`): `auto`, `heat`, `off`
  * Preset módok (`preset_modes`):
    * `none` (**Normál üzem**): kedvező tarifánál `target_temp + overheat`, egyébként `target_temp`.
    * `boost` (**Boost**): kedvező tarifánál `target_temp + overheat_boost`, egyébként `target_temp`.
  * Extra attribútumok:
    * `effective_target`: az aktuálisan érvényes, számított célhőmérséklet
    * `active_overheat`: a jelenleg aktív túlfűtés mértéke (°C)
    * `cheap_power_active`: kedvező árszabású időszak aktív-e (`true`/`false`)
* **`sensor.<nev>_effektiv_celhomerseklet`** – A pillanatnyi, túlfűtéssel korrigált célhőmérséklet (°C).
* **`number.<nev>_overheating`** – Az aktuálisan használt túlfűtési érték (csúszka, °C).
* **`number.<nev>_normal_overheating`** – A tárolt normál túlfűtési érték visszaállításhoz (csúszka, °C).
* **`number.<nev>_boost_overheating`** – A Boost módhoz használt túlfűtési érték (csúszka, °C).
* **`button.<nev>_normal_tulfutes_visszaallitasa`** – Visszaállítja az aktuális `Overheating` értéket a `Normál overheating` értékére, és azonnal frissíti a termosztátot és a szenzort.

## Telepítés

### HACS (egyéni repóként)
1. Nyisd meg a **HACS**-t a Home Assistantban.
2. Kattints a jobb felső sarokban a három pont menüre → **Custom repositories**.
3. Add hozzá a repót:
   * URL: `https://github.com/bbkbarbar/smart_floor_thermostat_2`
   * Kategória: `Integration`
4. Keresd meg a **Smart Floor Thermostat 2** integrációt, töltsd le, majd indítsd újra a Home Assistantot.

### Manuális telepítés
1. Töltsd le a repó tartalmát: `https://github.com/bbkbarbar/smart_floor_thermostat_2`
2. Másold a `custom_components/smart_floor_thermostat_2` mappát a Home Assistant konfigurációs könyvtárába (`/config/custom_components/`).
3. Indítsd újra a Home Assistantot.

## Beállítás

1. Lépj a **Beállítások → Eszközök és szolgáltatások → Integráció hozzáadása** menübe.
2. Keresd ki a **Smart Floor Thermostat 2** integrációt.
3. Add meg a szükséges adatokat:
   * **Termosztát neve**
   * **Hőmérséklet-szenzor** (`sensor`)
   * **Kazán kapcsoló** (`switch` vagy `input_boolean`)
   * **Kedvező árszabású időszak jelző** (`binary_sensor`, opcionális)
   * **Alapértelmezett overheating (°C)**
   * **Overheating minimum / maximum (csúszka) (°C)**
   * **Boost overheating minimum / maximum (csúszka) (°C)**
   * **cold_tolerance / hot_tolerance (°C)**
   * **Minimális kapcsolási időköz (mp)**
   * **Min / Max célhőmérséklet és lépésköz**

## Használat automatizmusokkal

### Túlfűtés ideiglenes módosítása (pl. éjszakára csökkentés)
```yaml
action: number.set_value
target:
  entity_id: number.padlofutes_overheating
data:
  value: 0.3
```

### Túlfűtés visszaállítása a normál értékre (pl. éjszaka hűvösebb periódus végén)
```yaml
action: button.press
target:
  entity_id: button.padlofutes_normal_tulfutes_visszaallitasa
```

## Változásnapló (Changelog)
### v2.0.0
* Külön repóba és domain alá szervezve: smart_floor_thermostat_2 (https://github.com/bbkbarbar/smart_floor_thermostat_2).
* Eltávolítva a beépített éjszakai/nappali időablak-kezelés (time.py, night_start, night_end, overheat_day, overheat_night).
* Boost mód pontosítása: A cheap_power_sensor ellenőrzése a Boost módra is vonatkozik (csak kedvező tarifánál fűt túl).
* Hozzáadva a sensor.<nev>_effektiv_celhomerseklet entitás az aktuális számított célhőmérséklet követéséhez.
* A number entitások BOX helyett SLIDER módban jelennek meg, a config_flow-ban állítható min/max határokkal.
* Hozzáadva a number.<nev>_normal_overheating tároló és a button.<nev>_normal_tulfutes_visszaallitasa gomb az egyszerű automatizáláshoz.
* v2.0.6: Eco -mód hozzáadása
