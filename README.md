# Statistisches Energie-Modell

Analyse des Zusammenhangs zwischen Wetter, Strompreisen und Wärmelast

## 🎯 Projektziel

Modellierung der Zusammenhänge zwischen:
- **Wetter**: Wind, Temperatur, Sonneneinstrahlung (DWD)
- **Strom**: PV/Wind-Erzeugung, Preise (SMARD)
- **Wärme**: Fernwärme/Erdgas-Lasten (eigene Daten)

**Besonderheiten:**
- ✅ Multi-Station-Support: Mehrere Wetterstationen gleichzeitig
- ✅ Feature-Importance-Analyse: Welche Station erklärt Strompreis am besten?
- ✅ Zeitliche Gewichtung: Neuere Daten höher gewichtet
- ✅ Saisonalität berücksichtigt

## 📁 Projektstruktur

```
projekt/
├── config/
│   └── model_config.yaml      # Konfiguration (Stationen, Zeitraum, etc.)
├── data/
│   ├── raw/                   # Rohdaten von APIs
│   └── processed/             # Aufbereitete Daten
├── scripts/
│   ├── data_loaders/
│   │   ├── load_dwd.py       # DWD Wetterdaten
│   │   └── load_smard.py     # SMARD Stromdaten
│   ├── preprocessing/         # Daten-Synchronisation
│   ├── models/                # ML-Modelle
│   └── utils/                 # Hilfsfunktionen
├── results/
│   ├── plots/                 # Visualisierungen
│   └── metrics/               # Modell-Metriken
└── notebooks/                 # Jupyter Notebooks für Exploration
```

## 🚀 Quick Start

### 1. Installation

```bash
cd /home/claude
pip install -r requirements.txt --break-system-packages
```

### 2. Konfiguration anpassen

Editiere `config/model_config.yaml`:

```yaml
# Stationen hinzufügen/entfernen
weather_stations:
  - name: "München"
    id: "03379"
    priority: 1
  
  - name: "Hamburg"     # Einfach auskommentieren aktiviert!
    id: "01975"
    priority: 2
```

### 3. Daten laden

**DWD-Daten:**
```bash
python scripts/data_loaders/load_dwd.py
```

**SMARD-Daten:**
```bash
python scripts/data_loaders/load_smard.py
```

### 4. Explorative Analyse (kommt später)
```bash
python scripts/analysis/exploratory.py
```

### 5. Modell trainieren (kommt später)
```bash
python scripts/models/train_model.py
```

## 🔧 Multi-Station-Workflow

### Stationen hinzufügen

1. Öffne `config/model_config.yaml`
2. Füge neue Station zur Liste hinzu:
```yaml
weather_stations:
  - name: "Berlin"
    id: "00433"  # Station-ID vom DWD
    priority: 2
```
3. Loader neu ausführen - Station wird automatisch geladen!

### Verfügbare DWD-Stationen finden

```python
from scripts.data_loaders.load_dwd import DWDLoader
loader = DWDLoader()
loader.get_available_stations()  # Zeigt alle Stationen
```

### Feature-Importance-Analyse

Nach Modell-Training:
```python
# Bei Ridge/Lasso: Koeffizienten
coefficients = model.coef_
feature_names = ['temp_muenchen', 'solar_muenchen', 'temp_hamburg', ...]

# Bei Random Forest: Feature Importance
importance = model.feature_importances_
```

**Interpretation:**
- Hohe Koeffizienten/Importance → Station korreliert stark
- → Diese Station ist relevant für Zielvariable (z.B. Strompreis)

## 📊 Datenformat

### DWD-Output (Wide-Format):
```
timestamp           temp_muenchen  solar_muenchen  wind_muenchen  temp_hamburg  ...
2023-01-01 00:00    5.2           0.0              12.5           3.8
2023-01-01 01:00    4.9           0.0              13.2           3.5
...
```

### SMARD-Output:
```
timestamp           pv_mw    wind_mw    price_eur_mwh
2023-01-01 00:00    0.0      15234.5    45.2
2023-01-01 01:00    0.0      16102.3    42.8
...
```

## 🐛 Debugging

Alle Loader haben ausführliche Debug-Ausgaben:

```
[INFO] Lade Daten...
[DEBUG] DataFrame Shape: (8760, 15)
[DEBUG] Spalten: ['timestamp', 'temp_muenchen', ...]
[VALIDATION] Prüfe DataFrame...
[SUCCESS] ✅ Alle Daten geladen!
```

Bei Fehlern:
1. Prüfe Debug-Ausgaben
2. Schaue in Traceback
3. Validierung zeigt fehlende/fehlerhafte Daten

## 📝 Status-Dateien

- **STATUS.md**: Aktueller Projektstand, schnelle Orientierung
- **projekt_todo_logbuch.md**: Vollständige Todo-Liste mit Phasen
- **README.md**: Diese Datei

## 🔄 Zwischen Chats wechseln

Für neuen Chat:
1. Lies `STATUS.md` - zeigt aktuellen Stand
2. Prüfe Todo-Liste in `projekt_todo_logbuch.md`
3. Fahre mit nächstem Todo fort

## 🎓 Weiterführende Infos

### Datenquellen
- **DWD**: https://opendata.dwd.de/
- **SMARD**: https://www.smard.de/
- **wetterdienst Library**: https://github.com/earthobservations/wetterdienst

### Modell-Optionen (später)
- Linear Regression (Baseline)
- Ridge/Lasso (mit Regularisierung)
- Random Forest (nicht-linear)
- XGBoost (höchste Genauigkeit)
- SARIMAX (Zeitreihen-spezifisch)

---

**Erstellt:** 2024-11-24  
**Status:** MVP Phase 2 abgeschlossen ✅ (Beide Loader funktionieren!)

## 🎉 Erfolgreiche Datenladung

**DWD Wetterdaten:**
- ✅ 35.029 Zeilen (2023-2024, stündlich)
- ✅ München: Temperatur, Wind, Sonne, Druck, Niederschlag
- ✅ Gespeichert in: `data/raw/dwd_weather_raw.csv`

**SMARD Stromerzeugung:**
- ✅ 17.498 Zeilen (2023-2024, stündlich)
- ✅ PV-Erzeugung Deutschland-weit (Ø 4.189 MW)
- ✅ Gespeichert in: `data/raw/smard_data_raw.csv`

**Nächster Schritt:** MVP-4 - Daten synchronisieren und mergen
