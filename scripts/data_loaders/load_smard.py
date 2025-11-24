"""
SMARD Data Loader
Lädt Strommarktdaten von der SMARD-API (Bundesnetzagentur)
Mit ausführlichen Debug-Ausgaben für einfaches Troubleshooting
"""

import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
from pathlib import Path
import yaml
import time
from tqdm import tqdm


class SMARDLoader:
    """
    Lädt Strommarktdaten von SMARD
    """
    
    # SMARD API Endpoints
    BASE_URL = "https://www.smard.de/app/chart_data"
    
    # Wichtige Filter-IDs (von SMARD)
    FILTERS = {
        'pv': 4066,           # Photovoltaik
        'wind_offshore': 1225, # Wind Offshore
        'wind_onshore': 1224,  # Wind Onshore
        'wind_total': 4067,    # Wind gesamt
        'price_day_ahead': 4169, # Day-Ahead Börsenstrompreis
        'total_load': 410,     # Tatsächliche Gesamtlast
    }
    
    def __init__(self, config_path=None):
        """Initialisierung mit Config-Datei"""
        print(f"\n{'='*60}")
        print(f"[INIT] SMARD Loader initialisiert")
        print(f"{'='*60}")
        
        # Wenn kein Pfad angegeben, verwende relativen Pfad zum Script
        if config_path is None:
            script_dir = Path(__file__).parent.parent.parent
            config_path = script_dir / "config" / "model_config.yaml"
        
        print(f"[INFO] Config-Pfad: {config_path}")
        
        self.config = self._load_config(config_path)
        self.start_date = self.config['timeframe']['start']
        self.end_date = self.config['timeframe']['end']
        
        print(f"[CONFIG] Zeitraum: {self.start_date} bis {self.end_date}")
        
    def _load_config(self, config_path):
        """Lädt YAML-Config"""
        print(f"[INFO] Lade Config von: {config_path}")
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        print(f"[SUCCESS] Config geladen")
        return config
    
    def load_data(self, data_types=['pv'], region='DE', save_raw=True):
        """
        Lädt Daten von SMARD
        
        Args:
            data_types: Liste von Datentypen ['pv', 'wind_total', 'price_day_ahead']
            region: Region-Code (DE für Deutschland)
            save_raw: Speichern der Rohdaten
            
        Returns:
            pd.DataFrame mit Spalten: timestamp, pv_mw, wind_mw, price_eur, etc.
        """
        print(f"\n{'='*60}")
        print(f"[START] Lade SMARD-Daten")
        print(f"{'='*60}\n")
        
        all_data = []
        
        for data_type in data_types:
            print(f"\n{'─'*60}")
            print(f"[DATA TYPE] {data_type}")
            print(f"{'─'*60}")
            
            try:
                df = self._load_single_type(data_type, region)
                
                if df is not None and not df.empty:
                    all_data.append(df)
                    print(f"[SUCCESS] ✅ {data_type}: {len(df)} Datensätze geladen")
                else:
                    print(f"[WARNING] ⚠️ {data_type}: Keine Daten verfügbar")
                    
            except Exception as e:
                print(f"[ERROR] ❌ Fehler bei {data_type}: {str(e)}")
                continue
        
        if not all_data:
            print(f"\n[ERROR] ❌ Keine Daten geladen!")
            return None
        
        # Kombiniere alle Datentypen
        print(f"\n{'='*60}")
        print(f"[MERGE] Kombiniere {len(all_data)} Datentyp(en)")
        print(f"{'='*60}")
        
        combined_df = all_data[0]
        for df in all_data[1:]:
            combined_df = combined_df.merge(
                df,
                on='timestamp',
                how='outer'
            )
        
        # Sortiere nach Zeit
        combined_df = combined_df.sort_values('timestamp').reset_index(drop=True)
        
        # Validierung
        self._validate_dataframe(combined_df, "SMARD Datensatz")
        
        # Speichern
        if save_raw:
            script_dir = Path(__file__).parent.parent.parent
            output_path = script_dir / "data" / "raw" / "smard_data_raw.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            combined_df.to_csv(output_path, index=False)
            print(f"[SAVE] 💾 Daten gespeichert: {output_path}")
        
        print(f"\n[SUCCESS] ✅ Alle Datentypen erfolgreich geladen!")
        return combined_df
    
    def _load_single_type(self, data_type, region):
        """
        Lädt einen einzelnen Datentyp von SMARD
        NEUE KORREKTE 2-SCHRITT-METHODE
        """
        print(f"[INFO] Lade {data_type}...")
        
        if data_type not in self.FILTERS:
            print(f"[ERROR] Unbekannter Datentyp: {data_type}")
            return None
        
        filter_id = self.FILTERS[data_type]
        print(f"[DEBUG] Filter-ID: {filter_id}")
        
        try:
            # SCHRITT 1: Hole verfügbare Timestamps
            index_url = f"{self.BASE_URL}/{filter_id}/{region}/index_hour.json"
            print(f"[API] Hole Timestamps: {index_url}")
            
            response = requests.get(index_url, timeout=30)
            if response.status_code != 200:
                print(f"[ERROR] Index-Abfrage fehlgeschlagen: {response.status_code}")
                return None
            
            timestamps = response.json()['timestamps']
            print(f"[DEBUG] Gefundene Timestamps: {len(timestamps)}")
            
            if not timestamps:
                print(f"[WARNING] Keine Timestamps verfügbar")
                return None
            
            # Filtere Timestamps nach unserem Zeitraum
            start_ts = int(datetime.strptime(self.start_date, "%Y-%m-%d").timestamp() * 1000)
            end_ts = int(datetime.strptime(self.end_date, "%Y-%m-%d").timestamp() * 1000)
            
            relevant_timestamps = [ts for ts in timestamps if start_ts <= ts <= end_ts]
            print(f"[DEBUG] Relevante Timestamps im Zeitraum: {len(relevant_timestamps)}")
            
            if not relevant_timestamps:
                print(f"[WARNING] Keine Timestamps im gewünschten Zeitraum")
                return None
            
            # SCHRITT 2: Lade Daten von ALLEN relevanten Timestamps
            all_data = []
            
            print(f"[INFO] Lade Daten von {len(relevant_timestamps)} Timestamp(s)...")
            
            for i, timestamp in enumerate(relevant_timestamps, 1):
                data_url = f"{self.BASE_URL}/{filter_id}/{region}/{filter_id}_{region}_hour_{timestamp}.json"
                
                if i % 10 == 0 or i == 1 or i == len(relevant_timestamps):
                    print(f"  [{i}/{len(relevant_timestamps)}] Lade Timestamp {timestamp}...")
                
                try:
                    response = requests.get(data_url, timeout=30)
                    
                    if response.status_code != 200:
                        print(f"  ⚠️ Timestamp {timestamp} fehlgeschlagen: {response.status_code}")
                        continue
                    
                    data = response.json()
                    
                    if 'series' not in data or not data['series']:
                        continue
                    
                    all_data.extend(data['series'])
                    
                except Exception as e:
                    print(f"  ⚠️ Fehler bei Timestamp {timestamp}: {str(e)}")
                    continue
            
            if not all_data:
                print(f"[WARNING] Keine Daten geladen")
                return None
            
            print(f"[DEBUG] Gesamt Datenpunkte: {len(all_data)}")
            
            # Konvertiere zu DataFrame
            df = pd.DataFrame(all_data, columns=['timestamp_ms', 'value'])
            df['timestamp'] = pd.to_datetime(df['timestamp_ms'], unit='ms')
            
            # Entferne Duplikate
            df = df.drop_duplicates(subset=['timestamp'])
            
            # Filtere auf unseren Zeitraum
            df = df[(df['timestamp'] >= self.start_date) & (df['timestamp'] <= self.end_date)]
            
            # Spaltenname
            column_name = self._get_column_name(data_type)
            df = df[['timestamp', 'value']].rename(columns={'value': column_name})
            
            print(f"[DEBUG] Nach Filterung: {len(df)} Zeilen")
            print(f"[DEBUG] Zeitraum: {df['timestamp'].min()} bis {df['timestamp'].max()}")
            
            print(f"\n[PREVIEW] Erste 3 Zeilen:")
            print(df.head(3))
            
            print(f"\n[STATS] {column_name}:")
            print(f"  Min: {df[column_name].min():.2f}")
            print(f"  Max: {df[column_name].max():.2f}")
            print(f"  Mean: {df[column_name].mean():.2f}")
            
            return df
            
        except Exception as e:
            print(f"[ERROR] Exception: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return None
    
    def _get_column_name(self, data_type):
        """Generiert sprechenden Spaltennamen"""
        mapping = {
            'pv': 'pv_mw',
            'wind_offshore': 'wind_offshore_mw',
            'wind_onshore': 'wind_onshore_mw',
            'wind_total': 'wind_mw',
            'price_day_ahead': 'price_eur_mwh',
            'total_load': 'load_mw'
        }
        return mapping.get(data_type, data_type)
    
    def _validate_dataframe(self, df, name="DataFrame"):
        """Validiert DataFrame und gibt Debug-Infos aus"""
        print(f"\n{'─'*60}")
        print(f"[VALIDATION] Prüfe {name}")
        print(f"{'─'*60}")
        
        if df is None:
            print(f"[ERROR] ❌ DataFrame ist None!")
            return False
        
        if df.empty:
            print(f"[ERROR] ❌ DataFrame ist leer!")
            return False
        
        print(f"[INFO] ✅ Shape: {df.shape}")
        print(f"[INFO] ✅ Spalten: {df.columns.tolist()}")
        print(f"[INFO] ✅ Zeitraum: {df['timestamp'].min()} bis {df['timestamp'].max()}")
        print(f"[INFO] ✅ Anzahl Zeitstempel: {len(df)}")
        
        # Null-Werte
        null_counts = df.isnull().sum()
        if null_counts.sum() > 0:
            print(f"\n[WARNING] ⚠️ Null-Werte gefunden:")
            for col, count in null_counts[null_counts > 0].items():
                pct = (count / len(df)) * 100
                print(f"  - {col}: {count} ({pct:.1f}%)")
        else:
            print(f"[INFO] ✅ Keine Null-Werte")
        
        # Statistiken
        print(f"\n[STATS] Deskriptive Statistiken:")
        print(df.describe())
        
        return True
    
    def list_available_types(self):
        """Zeigt verfügbare Datentypen"""
        print(f"\n{'='*60}")
        print(f"[INFO] Verfügbare SMARD Datentypen:")
        print(f"{'='*60}")
        
        for key, filter_id in self.FILTERS.items():
            print(f"  - {key:20} (Filter-ID: {filter_id})")


# Test-Funktion
if __name__ == "__main__":
    print("="*60)
    print("SMARD LOADER TEST")
    print("="*60)
    
    loader = SMARDLoader()
    
    # Zeige verfügbare Typen
    loader.list_available_types()
    
    # Lade PV-Daten als Test
    df = loader.load_data(data_types=['pv'])
    
    if df is not None:
        print(f"\n{'='*60}")
        print(f"[FINAL] Erfolgreich geladen!")
        print(f"{'='*60}")
        print(f"Shape: {df.shape}")
        print(f"Spalten: {df.columns.tolist()}")
