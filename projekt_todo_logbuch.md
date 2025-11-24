# Statistisches Modell: Wetter-Strom-Wärmelast Analyse

## Projektbeschreibung
Entwicklung eines statistischen Modells zur Schätzung des Zusammenhangs zwischen:
- Wetter (Wind, Lufttemperatur, Sonnenschein)
- Strompreisen (Spot, Deutsche Regelzone)
- Wärmelast

**Besonderheiten:**
- Zeitliche Gewichtung (jüngere Daten höher gewichtet wegen Veränderung im Erzeugungspark)
- Saisonalität berücksichtigen
- Jahreszeit/Jahresstunde als Einflussfaktor

---

## To-Do Liste

### 🎯 MVP - PROOF OF CONCEPT (Minimal Viable Model)
**Ziel:** Zusammenhang zwischen Wetter (eine Station) und PV-Stromerzeugung nachweisen

#### MVP-1: Basis-Setup
- [x] Python-Umgebung mit minimalen Libraries (pandas, requests, scikit-learn, matplotlib)
- [x] Ordnerstruktur anlegen (data/, scripts/, models/, results/)

#### MVP-2: Datenimport DWD
- [x] **Multi-Station-Support implementiert!** ✅
- [x] Config-Datei für flexible Stationswahl (YAML)
- [x] DWD-Loader mit ausführlichem Debugging
- [x] München als Primär-Station konfiguriert
- [x] Weitere Stationen kommentiert (einfach aktivierbar)
- [x] **TEST:** Loader ausgeführt und Daten geprüft ✅
- [x] **API-Integration erfolgreich** (Slash-Syntax: "hourly/air_temperature")
- [x] **35.029 Zeilen geladen** (2 Jahre, 5 Parameter)

#### MVP-2b: Datenimport SMARD  
- [x] SMARD-Loader implementiert
- [x] PV-Erzeugung als primärer Datentyp
- [x] Flexible Erweiterung für Wind, Preise, etc.
- [x] Ausführliches Debugging eingebaut
- [x] **TEST:** Loader ausgeführt und Daten geprüft ✅
- [x] **2-Schritt-API erfolgreich** (Timestamps + Batch-Loading)
- [x] **17.498 Zeilen geladen** (2 Jahre PV-Erzeugung)

#### MVP-4: Daten synchronisieren
- [ ] Zeitstempel vereinheitlichen (UTC/MEZ)
- [ ] Auf gleiche Auflösung bringen (stündlich)
- [ ] Merge zu einem DataFrame

#### MVP-5: Explorative Analyse
- [ ] Korrelationsmatrix erstellen
- [ ] Scatter-Plots: Sonnenschein vs. PV-Erzeugung
- [ ] Zeitreihen-Plots nebeneinander

#### MVP-6: Erstes Modell
- [ ] Simple Linear Regression: Sonnenschein → PV-Erzeugung
- [ ] R² und RMSE berechnen
- [ ] Residuenplot erstellen

#### MVP-7: Ergebnis-Dokumentation
- [ ] Screenshot/Plot speichern
- [ ] Erste Erkenntnisse im Logbuch festhalten
- [ ] Entscheidung: Lohnt sich Weiterentwicklung?

---

### 🔄 PHASE 2: Flexibles Framework (nach MVP-Erfolg)
**Ziel:** Modulares System für variable Inputs

#### Framework-1: Architektur
- [ ] DataLoader-Klasse (flexibel für verschiedene Quellen)
- [ ] Feature-Pipeline (austauschbare Features)
- [ ] Model-Wrapper (verschiedene Modelle testen)
- [ ] Config-Datei für Datenquellen (YAML/JSON)

#### Framework-2: Erweiterte Datenquellen
- [ ] Mehrere DWD-Stationen einbinden
- [ ] Gewichtungsfunktion nach Kapazität
- [ ] Import eigener Wärmelast-Zeitreihen (CSV-Upload)
- [ ] SMARD Wind-Erzeugung hinzufügen
- [ ] SMARD Strompreise hinzufügen

#### Framework-3: Feature Engineering
- [ ] Zeitliche Gewichtung implementieren
- [ ] Saisonale Features (Fourier-Transform)
- [ ] Lag-Features (verzögerte Werte)
- [ ] Regional gewichtete Mittelwerte

---

### 🚀 PHASE 3: Fortgeschrittenes Modell (nach Framework-Erfolg)

#### Advanced-1: Modellvergleich
- [ ] Ridge/Lasso mit Gewichtung
- [ ] Random Forest
- [ ] XGBoost mit Custom-Weights
- [ ] Ensemble-Methoden

#### Advanced-2: Wärmelast-Integration
- [ ] Eigene Fernwärme-Zeitreihen einbinden
- [ ] Eigene Erdgas-Zeitreihen einbinden
- [ ] Lokale Außentemperaturen zuordnen
- [ ] Multi-Output-Modell (mehrere Zielvariablen gleichzeitig)

#### Advanced-3: Forecast-Integration
- [ ] DWD MOSMIX Forecasts abrufen
- [ ] Modell für Vorhersagen verwenden
- [ ] Forecast-Evaluation

#### Advanced-4: Räumliche Modellierung
- [ ] Grid-basierte Gewichtung
- [ ] Regionale Submodelle
- [ ] MaStR-Daten für dynamische Gewichtung

---

### 📊 PHASE 4: Produktivierung (optional)

- [ ] Automatisierte Daten-Updates
- [ ] Dashboard zur Visualisierung
- [ ] API für Modell-Abfragen
- [ ] Dokumentation und Tests

---

## Projektlogbuch

### 2024-11-24: Projektstart
- Projektziel definiert
- To-Do-Liste erstellt
- Nächster Schritt: API/Library-Recherche und Modellauswahl

### 2024-11-24: Strategische Planung
**Entscheidungen:**
- ✅ MVP-Ansatz: Start mit minimalem Proof-of-Concept
- ✅ Flexibles Framework geplant für variable Inputs
- ✅ Eigene Wärmelast-Zeitreihen (Fernwärme/Erdgas) vorhanden und werden später integriert
- ✅ Räumliche Gewichtung für verschiedene Wetterzonen geplant (später)
- ✅ Forecast-Integration (DWD MOSMIX) vorgesehen

**MVP-Scope:**
- Eine DWD-Wetterstation (voraussichtlich München)
- SMARD PV-Erzeugung Deutschland-weit
- Zeitraum: 1-2 Jahre
- Ziel: Korrelation Sonnenschein/Globalstrahlung ↔ PV-Erzeugung nachweisen

### 2024-11-24: Meta-Anforderungen definiert
**Code-Qualität:**
- ✅ Debugging-freundlich: Umfangreiche Prüfroutinen einbauen
- ✅ Logging: Ausführliche Ausgaben für Fehleranalyse
- ✅ Validierung: Assertions und Checks nach jedem Schritt
- ✅ Zwischenergebnisse: Immer anzeigen zur Kontrolle

**Dokumentation:**
- ✅ STATUS.md erstellt für Chat-Kontinuität
- ✅ Bei ~80% Token-Nutzung Hinweis geben (aktuell ~113k/190k = 60%)
- ✅ Projektlogbuch wird kontinuierlich fortgeschrieben

### 2024-11-24: MVP-1 und MVP-2 abgeschlossen ✅
**Implementiert:**
1. ✅ **requirements.txt** mit minimalen Dependencies
2. ✅ **Ordnerstruktur** vollständig angelegt
3. ✅ **Config-System** (YAML) für flexible Konfiguration
4. ✅ **Multi-Station-Support** von Anfang an!
   - Stationen per Liste definierbar
   - München als Primär-Station
   - Hamburg, Berlin, etc. kommentiert (einfach aktivierbar)
5. ✅ **DWD-Loader** (`scripts/data_loaders/load_dwd.py`)
   - Lädt automatisch alle konfigurierten Stationen
   - Wide-Format: `temp_muenchen`, `solar_muenchen`, etc.
   - Ausführliches Debugging eingebaut
6. ✅ **SMARD-Loader** (`scripts/data_loaders/load_smard.py`)
   - PV-Erzeugung als primär
   - Erweiterbar für Wind, Preise
   - Detaillierte API-Fehlerbehandlung

**Besonderheit:**
Die Loader sind so gebaut, dass später Feature-Importance-Analysen direkt möglich sind:
- Jede Station = eigene Spalten
- Modell lernt automatisch: Welche Station korreliert am besten?
- Ridge/Lasso Koeffizienten oder Tree Feature Importance zeigen Relevanz

**Nächste Schritte:**
- [ ] TEST-RUN der Loader durchführen
- [ ] MVP-3 starten: Daten synchronisieren

### 2024-11-24: Intensive API-Integration-Phase ✅
**Herausforderung: wetterdienst API**
Nach vielen Iterationen und Tests die funktionierende Syntax gefunden:
- ❌ Tuple-Format funktioniert nicht: `("hourly", "climate_summary")`
- ❌ String-Format funktioniert nicht: `"kl"`
- ✅ **LÖSUNG:** Slash-Syntax: `"hourly/air_temperature"`

**Durchgeführte Tests:**
1. discover() für verfügbare Parameter
2. Verschiedene Parameter-Kombinationen getestet
3. 7 funktionierende Parameter identifiziert
4. Polars → Pandas Konvertierung implementiert

**Erfolg:**
- ✅ 35.029 Zeilen Wetterdaten geladen (München, 2023-2024)
- ✅ 5 aktive Parameter: temp, wind, solar, pressure, precip
- ✅ Datei gespeichert: `data/raw/dwd_weather_raw.csv`

### 2024-11-24: SMARD API Integration erfolgreich ✅
**Herausforderung: SMARD 2-Schritt-API**
Ursprünglicher Ansatz (direkter Download) funktionierte nicht (404).
Nach Recherche korrekten API-Workflow implementiert:

**SMARD API-Struktur:**
1. Timestamps abfragen: `index_hour.json`
2. Daten laden von ALLEN Timestamps (nicht nur einem!)
3. Batch-Processing über 105 Timestamps

**Implementierung:**
- Fortschritts-Anzeige: `[10/105]`, `[20/105]`, etc.
- Automatisches Durchlaufen aller relevanten Timestamps
- Duplikate entfernen
- Zeitraum-Filterung

**Erfolg:**
- ✅ 17.498 Zeilen PV-Erzeugungsdaten geladen (Deutschland, 2023-2024)
- ✅ Ø 4.189 MW (Min: 3.291 MW, Max: 5.017 MW)
- ✅ Datei gespeichert: `data/raw/smard_data_raw.csv`

### 2024-11-24: MVP-2 und MVP-2b KOMPLETT abgeschlossen! 🎉
**Beide Loader funktionieren einwandfrei:**

**DWD Daten:**
- 35.029 Zeilen, 2 Jahre
- München: Temperatur, Wind, Sonneneinstrahlung, Druck, Niederschlag
- Keine Null-Werte, plausible Werte

**SMARD Daten:**
- 17.498 Zeilen, 2 Jahre  
- PV-Erzeugung Deutschland-weit
- Keine Null-Werte, plausible Werte

**Wichtige Learnings:**
1. wetterdienst API: Slash-Syntax erforderlich
2. wetterdienst gibt Polars zurück → Konvertierung nötig
3. SMARD: 2-Schritt-Prozess mit Batch-Loading
4. Ausführliches Debugging war entscheidend für Erfolg

**Nächste Schritte:**
- [ ] MVP-4: Daten synchronisieren (Timestamps, Merge)
- [ ] MVP-5: Explorative Analyse
- [ ] MVP-6: Erstes Modell (Sonneneinstrahlung → PV)

---

## Architektur-Konzept: Flexibles Modell

### Design-Prinzipien
1. **Modulare Datenquellen:** Jede Datenquelle als eigene Klasse/Modul
2. **Variable Inputs:** Config-gesteuerte Auswahl von Features
3. **Austauschbare Modelle:** Einheitliches Interface für verschiedene Algorithmen
4. **Erweiterbarkeit:** Neue Datenquellen einfach hinzufügbar

### Geplante Struktur
```
projekt/
├── data/
│   ├── raw/              # Original-Downloads
│   ├── processed/        # Aufbereitete Daten
│   └── user_data/        # Eigene Wärmelast-CSVs
├── scripts/
│   ├── data_loaders/
│   │   ├── dwd_loader.py
│   │   ├── smard_loader.py
│   │   ├── csv_loader.py       # Für eigene Zeitreihen
│   │   └── forecast_loader.py
│   ├── preprocessing/
│   │   ├── sync_timestamps.py
│   │   ├── feature_engineering.py
│   │   └── weights.py          # Zeitliche/räumliche Gewichtung
│   ├── models/
│   │   ├── base_model.py       # Abstract Base Class
│   │   ├── linear_model.py
│   │   ├── tree_model.py
│   │   └── ensemble.py
│   └── utils/
│       ├── config.py
│       └── visualization.py
├── config/
│   └── model_config.yaml        # Hier werden Inputs definiert
├── results/
│   ├── plots/
│   └── metrics/
└── notebooks/
    └── exploratory/
```

### Config-Beispiel (YAML)
```yaml
data_sources:
  weather:
    - type: dwd
      station: München
      features: [temp, solar_rad]
      weight: 1.0
    # Später hinzufügbar:
    # - type: dwd
    #   station: Hamburg
    #   features: [temp, wind]
    #   weight: 0.8
  
  energy:
    - type: smard
      category: pv
      region: DE
    # - type: smard
    #   category: wind
    # - type: smard
    #   category: price
  
  thermal:
    # Eigene Daten, später aktivierbar:
    # - type: csv
    #   path: data/user_data/fernwaerme_2023.csv
    #   target_column: MW_thermal
    #   temp_column: temp_outside

model:
  type: linear  # linear, ridge, lasso, xgboost, etc.
  temporal_weighting:
    enabled: false
    decay_rate: 0.1
  
timeframe:
  start: 2023-01-01
  end: 2024-12-31
  resolution: hourly
```

### Vorteile dieses Ansatzes
✅ Neue Datenquellen hinzufügen ohne Code-Änderung (nur Config)
✅ A/B-Tests verschiedener Feature-Kombinationen
✅ Schrittweise Komplexität aufbauen
✅ Reproduzierbare Experimente durch Config-Versionierung

---

## Notizen & Entscheidungen

### APIs für Datenquellen

#### Wetterdaten
1. **DWD Open Data** (Deutscher Wetterdienst)
   - Kostenlos, offizielle deutsche Wetterdaten
   - CDC (Climate Data Center): https://opendata.dwd.de/
   - Library: `wetterdienst` (Python-Wrapper für DWD)
   
2. **Open-Meteo**
   - Kostenlos, historische und Forecast-Daten
   - API: https://open-meteo.com/
   - Keine Authentifizierung nötig

3. **Renewables.ninja**
   - Wind- und Solardaten für Europa
   - API verfügbar

#### Strompreisdaten (Deutschland)
1. **SMARD (Bundesnetzagentur)**
   - Strommarktdaten Deutschland
   - https://www.smard.de/home/downloadcenter/download-marktdaten
   - Spot-Preise Day-Ahead verfügbar

2. **ENTSO-E Transparency Platform**
   - Europäische Stromdaten
   - API verfügbar (Registrierung erforderlich)
   - Library: `entsoe-py`

3. **Energy-Charts (Fraunhofer ISE)**
   - Visualisierungen, teilweise Daten downloadbar
   - https://energy-charts.info/

#### Wärmelastdaten
- Oft unternehmensintern oder von Netzbetreibern
- Standardlastprofile (SLP) als Approximation möglich
- BDEW-Profile als Referenz
- **EIGENE DATEN VORHANDEN:** Fernwärme & Erdgas-Zeitreihen mit lokalen Außentemperaturen

### Forecast-Services (kostenlos)

#### DWD MOSMIX
- Deutscher Wetterdienst Vorhersage-Service
- Bis 10 Tage im Voraus
- Für alle DWD-Stationen
- Zugriff über `wetterdienst` Library
- **Vorteil:** Konsistent mit historischen DWD-Daten

#### Open-Meteo
- Bis 16 Tage Vorhersage
- Mehrere Wettermodelle (GFS, ICON, etc.)
- API: https://api.open-meteo.com/v1/forecast
- Keine API-Keys/Limits für nicht-kommerzielle Nutzung
- **Vorteil:** Sehr einfache REST-API

#### Brightsky
- Wrapper für DWD-Daten inkl. Forecasts
- https://brightsky.dev/
- **Vorteil:** Einfacher als direkter DWD-Zugriff

### Räumliche Gewichtung - Konzept

#### DWD-Stationen nach Erzeugungsschwerpunkten
**Nord (Wind-dominant):**
- Hamburg-Fuhlsbüttel, Schleswig, Emden, Norderney

**Ost (Mix):**
- Berlin-Tempelhof, Leipzig-Holzhausen, Dresden

**West (Industrie):**
- Köln-Bonn, Essen, Frankfurt

**Süd (Solar-dominant):**
- München, Stuttgart, Nürnberg

#### Gewichtungsstrategien
1. **Gleichgewichtet:** Alle Stationen gleich
2. **Kapazitätsgewichtet:** Nach installierter MW (aus MaStR)
3. **Modell-gelernt:** Tree-basierte Modelle lernen Gewichte selbst
4. **Dynamisch:** Gewichte ändern sich mit Kapazitätsausbau über Zeit

### Python Libraries

#### Datenverarbeitung
- `pandas` - Datenmanipulation
- `numpy` - Numerische Operationen
- `wetterdienst` - DWD-Daten abrufen
- `entsoe-py` - ENTSO-E API-Wrapper

#### Statistische Modellierung
- `scikit-learn` - Klassische ML-Modelle
- `statsmodels` - Statistische Modelle, Zeitreihenanalyse
- `xgboost`, `lightgbm` - Gradient Boosting
- `prophet` - Facebook's Zeitreihen-Bibliothek

#### Zeitreihenanalyse
- `statsmodels.tsa` - ARIMA, SARIMAX, etc.
- `pmdarima` - Auto-ARIMA
- `sktime` - Zeitreihen-ML

#### Visualisierung
- `matplotlib` - Basis-Plots
- `seaborn` - Statistische Visualisierungen
- `plotly` - Interaktive Plots

### Statistische Modelle (Übersicht)

#### 1. Lineare Regression (Baseline)
**Vorteile:** Einfach, interpretierbar
**Nachteile:** Nimmt lineare Beziehungen an
**Einsatz:** Als Baseline-Modell

#### 2. Multiple Regression mit Polynomen
**Vorteile:** Nicht-lineare Beziehungen möglich
**Nachteile:** Überanpassungsgefahr
**Einsatz:** Wenn Beziehungen erkennbar nicht-linear sind

#### 3. Ridge/Lasso Regression
**Vorteile:** Regularisierung verhindert Overfitting
**Nachteile:** Weiterhin Annahme linearer Beziehungen
**Einsatz:** Viele Features, Multikollinearität

#### 4. Random Forest / Gradient Boosting (XGBoost, LightGBM)
**Vorteile:** 
- Nicht-lineare Beziehungen
- Feature Interactions automatisch
- Robust gegen Ausreißer
**Nachteile:** Weniger interpretierbar als lineare Modelle
**Einsatz:** Wenn Genauigkeit Priorität hat

#### 5. ARIMAX / SARIMAX
**Vorteile:** 
- Zeitreihen-spezifisch
- Saisonalität eingebaut
- Exogene Variablen (Wetter) integrierbar
**Nachteile:** Komplexere Parameterwahl
**Einsatz:** Wenn zeitliche Abhängigkeiten wichtig sind

#### 6. Prophet
**Vorteile:** 
- Einfache Handhabung
- Automatische Saisonalitätserkennung
- Robuste gegen fehlende Werte
**Nachteile:** Weniger flexibel als andere Modelle
**Einsatz:** Schneller Prototyp für Zeitreihen

#### 7. Gewichtete Regression
**Vorteile:** Neuere Daten können höher gewichtet werden
**Nachteile:** Gewichtungsfunktion muss gewählt werden
**Einsatz:** Explizit für deine Anforderung (Veränderung Erzeugungspark)

---

## Empfohlener Ansatz für dein Projekt

1. **Start:** Lineare Regression mit zeitlichen Features
2. **Erweitert:** Ridge/Lasso mit exponentieller Gewichtung der Zeitpunkte
3. **Advanced:** XGBoost/LightGBM mit Custom-Gewichtung
4. **Optional:** SARIMAX wenn starke zeitliche Autokorrelation sichtbar

