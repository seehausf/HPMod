# PROJEKT STATUS - Statistisches Energie-Modell

**Letzte Aktualisierung:** 2024-11-24, Beginn des Projekts

---

## 🎯 AKTUELLER STAND

**Phase:** MVP-1 und MVP-2 ABGESCHLOSSEN ✅
**Nächster Schritt:** MVP-3 - Daten synchronisieren
**Status:** Bereit für ersten Test-Run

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

### Meta-Anforderungen:
- ✅ **Chat-Kontinuität**: Diese STATUS.md für schnelle Orientierung
- ✅ **Debugging-freundlich**: Code mit ausführlichen Prüfroutinen schreiben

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

### Test-Run der Loader (empfohlen vor weiter):
```bash
cd /home/claude
python scripts/data_loaders/load_dwd.py
python scripts/data_loaders/load_smard.py
```

### Danach MVP-3 bis MVP-7:
3. Daten synchronisieren (Zeitstempel, Auflösung)
4. Explorative Analyse (Korrelation, Plots)
5. Erstes Linear Regression Modell
6. Feature-Importance-Analyse (welche Station erklärt Strompreis am besten)
7. Ergebnis dokumentieren

---

## 💡 WICHTIGE IMPLEMENTATION-DETAILS

### Multi-Station-Support implementiert! ✅
**Config-Datei (model_config.yaml):**
- Stationen als Liste definierbar
- Einfach weitere Stationen hinzufügen/entfernen
- München ist aktuell als primäre Station konfiguriert

**DWD Loader:**
- Lädt automatisch ALLE in Config definierten Stationen
- Spalten: `temp_muenchen`, `solar_muenchen`, `wind_hamburg`, etc.
- Wide-Format ermöglicht später Feature-Importance-Analyse
- Ausführliches Debugging: Jeder Schritt wird geloggt

**SMARD Loader:**
- Flexible Datentypen: PV, Wind, Strompreis
- Einfach erweiterbar (Liste in Config)
- API-Fehler werden detailliert geloggt

### Debugging-Features eingebaut:
✅ Print-Statements bei jedem wichtigen Schritt
✅ Validierungsfunktionen für DataFrames
✅ Null-Werte-Analyse
✅ Deskriptive Statistiken automatisch
✅ Preview der ersten Zeilen
✅ Try-Catch mit Traceback

### Für später: Feature-Importance-Analyse
Mit dem Wide-Format (`temp_muenchen`, `temp_hamburg`, etc.) können wir:
1. Ridge/Lasso nutzen → Koeffizienten zeigen Wichtigkeit
2. Tree-basierte Modelle → Feature Importance direkt
3. Korrelationsmatrix → Visuell vergleichen

Beispiel-Workflow:
```python
# Nach Modell-Training:
feature_importance = model.feature_importances_  # bei Random Forest
# Sortiere nach Wichtigkeit
# → Zeigt welche Station(en) am besten korrelieren
```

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
