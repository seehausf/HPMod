# PROJEKT STATUS - Statistisches Energie-Modell

**Letzte Aktualisierung:** 2024-11-24, Beginn des Projekts

---

## 🎯 AKTUELLER STAND

**Phase:** MVP-2 und MVP-2b ABGESCHLOSSEN ✅ (nach intensivem API-Debugging!)
**Nächster Schritt:** MVP-4 - Daten synchronisieren
**Status:** Beide Loader funktionieren, Daten erfolgreich geladen!

---

## 📋 WAS BISHER GESCHAH

### Entscheidungen getroffen:
1. ✅ **MVP-First Ansatz**: Start mit minimalem Proof-of-Concept
   - Eine DWD-Wetterstation (München)
   - SMARD PV-Erzeugung
   - Simple Linear Regression
   - Ziel: Korrelation Sonnenschein ↔ PV nachweisen

2. ✅ **Flexibles Framework geplant**:
   - Config-gesteuerte Inputs (YAML)
   - Modulare DataLoader-Klassen
   - Austauschbare Modelle
   - Erweiterbar für neue Datenquellen

3. ✅ **Räumliche Gewichtung konzipiert**:
   - Mehrere DWD-Stationen nach Erzeugungsschwerpunkten
   - Nord (Wind), Süd (Solar), Ost/West (Mix)
   - Gewichtung nach installierter Kapazität (später mit MaStR)

4. ✅ **Forecast-Integration geplant**:
   - DWD MOSMIX (10 Tage Vorhersage)
   - Open-Meteo als Alternative

5. ✅ **Eigene Wärmelast-Daten vorhanden**:
   - Fernwärme-Zeitreihen
   - Erdgas-Zeitreihen
   - Mit korrelierenden Außentemperaturen
   - Integration in Phase 2/3 geplant

6. ✅ **wetterdienst API erfolgreich integriert** (nach intensivem Debugging!):
   - Slash-Syntax entdeckt: "hourly/air_temperature"
   - Polars → Pandas Konvertierung implementiert
   - 7 funktionierende Parameter identifiziert

7. ✅ **SMARD API 2-Schritt-Prozess implementiert**:
   - Erst Timestamps abfragen (index_hour.json)
   - Dann Daten von allen Timestamps laden
   - Automatisches Batch-Loading über 105 Timestamps

### Meta-Anforderungen:
- ✅ **Chat-Kontinuität**: Diese STATUS.md für schnelle Orientierung
- ✅ **Debugging-freundlich**: Code mit ausführlichen Prüfroutinen schreiben
- ✅ **Token-Tracking**: Aktuell ~111k/190k = 58% genutzt

---

## 📁 DATEIEN ERSTELLT

1. `/home/claude/projekt_todo_logbuch.md` - Haupt-Todo-Liste mit MVP-Struktur
2. `/home/claude/STATUS.md` - Diese Datei
3. `/home/claude/requirements.txt` - Python Dependencies
4. `/home/claude/config/model_config.yaml` - Konfiguration (MULTI-STATION!)
5. `/home/claude/scripts/data_loaders/load_dwd.py` - DWD Loader mit Multi-Station-Support
6. `/home/claude/scripts/data_loaders/load_smard.py` - SMARD Loader

**Ordnerstruktur:**
```
/home/claude/
├── config/
│   └── model_config.yaml
├── data/
│   ├── raw/
│   └── processed/
├── scripts/
│   ├── data_loaders/
│   │   ├── load_dwd.py
│   │   └── load_smard.py
│   ├── preprocessing/
│   ├── models/
│   └── utils/
├── results/
│   ├── plots/
│   └── metrics/
└── notebooks/
```

---

## 🔄 NÄCHSTE SCHRITTE

### Sofort (MVP-4):
1. Daten synchronisieren
   - DWD + SMARD CSVs laden
   - Zeitstempel vereinheitlichen (Timezone-Handling)
   - Merge zu einem DataFrame
   - Speichern als `data/processed/combined_data.csv`

### Danach (MVP-5 bis MVP-7):
2. Explorative Analyse
   - Korrelationsmatrix erstellen
   - Scatter-Plot: Sonneneinstrahlung vs. PV-Erzeugung
   - Zeitreihen-Plots nebeneinander
3. Erstes Linear Regression Modell
   - Sonneneinstrahlung → PV-Erzeugung
   - R² und RMSE berechnen
4. Feature-Importance-Analyse
   - Welche Wetterparameter erklären PV am besten?
5. Ergebnis dokumentieren

---

## 💡 WICHTIGE IMPLEMENTATION-DETAILS

### Multi-Station-Support implementiert! ✅
**Config-Datei (model_config.yaml):**
- Stationen als Liste definierbar
- Einfach weitere Stationen hinzufügen/entfernen
- München ist aktuell als primäre Station konfiguriert

### DWD Loader - ERFOLGREICH! ✅
**Funktionierende Syntax:** `parameters="hourly/air_temperature"` (Slash-Format!)

**Geladene Daten:**
- ✅ 35.029 Zeilen (2 Jahre: 2023-2024)
- ✅ Station: München (ID: 03379)
- ✅ 5 Parameter aktiv:
  - `hourly/air_temperature` → temp_münchen
  - `hourly/wind` → wind_münchen
  - `hourly/sun` → solar_münchen (WICHTIG für PV-Korrelation!)
  - `hourly/pressure` → pressure_münchen
  - `hourly/precipitation` → precip_münchen
- ✅ Datei: `data/raw/dwd_weather_raw.csv`

**Verfügbare Parameter (entdeckt):**
- hourly/air_temperature ✅
- hourly/temperature_air ✅
- hourly/precipitation ✅
- hourly/wind ✅
- hourly/pressure ✅
- hourly/sun ✅
- hourly/visibility ✅

**Wichtige Learnings:**
- wetterdienst gibt Polars DataFrames zurück → automatische Konvertierung zu pandas
- API erfordert Slash-Syntax: "resolution/parameter"
- Wide-Format ermöglicht später Feature-Importance-Analyse

### SMARD Loader - ERFOLGREICH! ✅
**Funktionierende Methode:** 2-Schritt-Prozess

**Geladene Daten:**
- ✅ 17.498 Zeilen (2 Jahre: 2023-2024)
- ✅ PV-Erzeugung Deutschland-weit
- ✅ Ø 4.189 MW (Min: 3.291 MW, Max: 5.017 MW)
- ✅ Datei: `data/raw/smard_data_raw.csv`

**API-Struktur:**
1. Timestamps abfragen: `index_hour.json`
2. Daten laden von allen Timestamps: `{filter}_{region}_hour_{timestamp}.json`
3. 105 Timestamps durchlaufen für kompletten Zeitraum

**Verfügbare Datentypen:**
- pv (4066) ✅ geladen
- wind_offshore (1225)
- wind_onshore (1224)
- wind_total (4067)
- price_day_ahead (4169)
- total_load (410)

### Debugging-Features eingebaut:
✅ Print-Statements bei jedem wichtigen Schritt
✅ Validierungsfunktionen für DataFrames
✅ Null-Werte-Analyse
✅ Deskriptive Statistiken automatisch
✅ Preview der ersten Zeilen
✅ Try-Catch mit Traceback
✅ Fortschritts-Anzeigen bei langen Downloads

### Datenqualität:
**DWD:**
- Vollständiger Zeitraum: 2023-01-01 bis 2024-12-31
- Keine Null-Werte
- Plausible Werte (Temp: -10.4°C bis 35.5°C)

**SMARD:**
- Vollständiger Zeitraum: 2023-01-01 bis 2024-12-31
- Keine Null-Werte
- Plausible Werte (PV: 3.291-5.017 MW)

---

## 💡 WICHTIGE KONTEXTINFORMATIONEN

### Datenquellen:
- **DWD:** Deutscher Wetterdienst, kostenlos, Library `wetterdienst`
- **SMARD:** Bundesnetzagentur Strommarktdaten, kostenlos
- **Eigene Daten:** CSV-Dateien mit Wärmelasten

### Technologie-Stack (geplant):
- Python 3.x
- pandas, numpy (Datenverarbeitung)
- scikit-learn (Modelle)
- matplotlib/seaborn (Visualisierung)
- requests (API-Zugriff)
- wetterdienst (DWD-Wrapper)

### Modell-Strategie:
1. Start: Simple Linear Regression
2. Erweitert: Ridge/Lasso mit zeitlicher Gewichtung
3. Advanced: XGBoost/LightGBM mit Custom-Weights
4. Optional: SARIMAX für Zeitreihen-Autokorrelation

---

## 🚨 OFFENE FRAGEN / TODOS

- [ ] Zeitraum für MVP festlegen (Vorschlag: 2023-2024, 2 Jahre)
- [ ] München als Station bestätigen (oder andere?)
- [ ] Auflösung: stündlich oder viertelstündlich?

---

## 📝 FÜR NEUEN CHAT

**Kontext wiederherstellen:**
1. Lies diese STATUS.md
2. Lies `/home/claude/projekt_todo_logbuch.md` (dort ist alles dokumentiert)
3. Prüfe welche Dateien in `/home/claude/` existieren
4. Fahre mit nächstem Todo-Punkt fort

**Aktueller Stand:**
- MVP-Planung abgeschlossen
- Bereit für Implementation (MVP-1)
- Keine Code-Dateien erstellt bisher
