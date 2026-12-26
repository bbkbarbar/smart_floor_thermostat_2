# Smart Floor Thermostat 2

<p align="center">
  <img src="custom_components/smart_floor_thermostat_2/brand/icon.png" alt="Smart Floor Thermostat logo" width="128">
</p>

Egy egyedi **Home Assistant** integráció (`custom_component`) kifejezetten **nagy tehetetlenségű padlófűtéshez** és **eltérő árszabású időszakokat** (pl. kedvezőbb és drágább tarifa-időszakokat) figyelő rendszerekhez. Teljesen MQTT- és extra hardvermentesen, közvetlenül a Home Assistant saját entitásait használja.

## Főbb funkciók

* **Szellőztetésbiztos mérés:** Bármilyen meglévő hőmérséklet-szenzorra köthető (pl. a több szoba közül csak a zárt ablakú helyiségek minimumát számoló template szenzorra).
* **Kedvező árszabású időszak kihasználása (Overheating):** Egy `binary_sensor` figyeli, mikor aktív a kedvező árszabású időszak. Ilyenkor a termosztát a beállított célhőmérséklet fölé fűt egy megadott értékkel (pl. `+0.5 °C`), hogy a kedvezőtlenebb árszabású időszakokban minél kevesebbszer kelljen bekapcsolnia a kazánnak.
* **Éjszakai / hajnali időablak:** Megadható egy időintervallum (pl. `22:00` – `04:00`), amikor kedvező árszabású időszak alatt is csak csökkentett overheating (pl. `+0.1 °C`) aktív, elkerülve a felesleges éjszakai túlfűtést, de időben visszakapcsolva a reggeli felkeléshez és a padlófűtés tehetetlenségéhez igazítva.
* **Valós idejű UI vezérlés:** A telepítés során a `climate` entitás mellé egy eszköz alá csoportosítva létrejönnek a közvetlenül a dashboardról állítható `number` és `time` entitások is:
  * *Nappali overheating* (`number`)
  * *Éjszakai overheating* (`number`)
  * *Éjszakai mód kezdete* (`time`)
  * *Nappali mód kezdete* (`time`)
* **Tesztbarát kapcsoló-kezelés:** A kazánt vezérlő entitás lehet `switch`, de akár `input_boolean` is (teszteléshez).
* **Állapotmegőrzés:** Újraindítás után visszaállítja a korábbi célhőmérsékletet, a fűtési módot (`heat` / `off`), valamint a UI-ról módosított overheating értékeket és időpontokat.

## Hogyan működik a vezérlés?

1. Ha a kedvező árszabású időszakot jelző `binary_sensor` állapota **`off`**, az aktív overheating `0.0 °C`.
2. Ha a `binary_sensor` állapota **`on`** (kedvező árszabású időszak):
   * Az éjszakai időablakon belül az *Éjszakai overheating* értékét használja.
   * Az időablakon kívül a *Nappali overheating* értékét használja.
3. Az **effektív célhőmérséklet:** `célhőmérséklet + aktív overheating`.
4. A kazán hiszterézissel kapcsol:
   * **Bekapcsol**, ha `aktuális hőmérséklet <= effektív cél - cold_tolerance`
   * **Kikapcsol**, ha `aktuális hőmérséklet >= effektív cél + hot_tolerance`
   *(A `min_cycle_duration` beállítással megakadályozható a túl sűrű ki-be kapcsolgatás.)*

A termosztát `extra_state_attributes` attribútumaiban bármikor ellenőrizhető az aktuális számítás: `effective_target`, `active_overheat`, `cheap_power_active`, `night_window_active`.

## Telepítés

### 1. HACS / Marketplace segítségével (ajánlott)
1. Nyisd meg a Home Assistantban a **HACS**-t (vagy a **Marketplace**-t).
2. Add hozzá egyéni tárolóként (*Custom repository* / *Hozzáadás GitHub-hivatkozásból*) ezt a repót:
   `https://github.com/bbkbarbar/smart_floor_thermostat`
   (Kategória: **Integration**)
3. Telepítsd a **Smart Floor Thermostat** integrációt.
4. Indítsd újra a Home Assistantot.

### 2. Manuális telepítés
1. Töltsd le a repót, és másold a `custom_components/smart_floor_thermostat` mappát a Home Assistant `config/custom_components/` könyvtárába.
2. Indítsd újra a Home Assistantot.

## Beállítás

1. Menj a **Beállítások → Eszközök és szolgáltatások → Integráció hozzáadása** menübe.
2. Keresd meg a **Smart Floor Thermostat** nevet.
3. Add meg a kért paramétereket:
   * **Termosztát neve:** pl. `Padlófűtés`
   * **Hőmérséklet-szenzor:** az aktuális hőmérsékletet adó `sensor` entitás
   * **Kazán kapcsoló:** `switch` vagy `input_boolean` entitás
   * **Kedvező árszabású időszak jelző:** opcionális `binary_sensor`
   * **Overheating értékek és időablakok:** kezdeti értékek (később a létrehozott entitásokon bármikor módosíthatók)
   * **Hiszterézis és minimális ciklusidő:** `cold_tolerance`, `hot_tolerance`, `min_cycle_duration`

## Licenc

MIT License