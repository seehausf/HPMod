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
    
    def __init__(self, config_path="config/model_config.yaml"):
        """Initialisierung mit Config-Datei"""
        print(f"\n{'='*60}")
        print(f"[INIT] SMARD Loader initialisiert")
        print(f"{'='*60}")
        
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
            output_path = Path("data/raw/smard_data_raw.csv")
            combined_df.to_csv(output_path, index=False)
            print(f"[SAVE] 💾 Daten gespeichert: {output_path}")
        
        print(f"\n[SUCCESS] ✅ Alle Datentypen erfolgreich geladen!")
        return combined_df
    
    def _load_single_type(self, data_type, region):
        """
        Lädt einen einzelnen Datentyp von SMARD
        
        Returns:
            pd.DataFrame mit timestamp und Wert-Spalte
        """
        print(f"[INFO] Lade {data_type}...")
        
        if data_type not in self.FILTERS:
            print(f"[ERROR] Unbekannter Datentyp: {data_type}")
            print(f"[INFO] Verfügbare Typen: {list(self.FILTERS.keys())}")
            return None
        
        filter_id = self.FILTERS[data_type]
        print(f"[DEBUG] Filter-ID: {filter_id}")
        
        # Zeitstempel für API (in Millisekunden)
        start_ts = int(datetime.strptime(self.start_date, "%Y-%m-%d").timestamp() * 1000)
        end_ts = int(datetime.strptime(self.end_date, "%Y-%m-%d").timestamp() * 1000)
        
        print(f"[DEBUG] Timestamp-Range: {start_ts} bis {end_ts}")
        
        try:
            # API-URL konstruieren
            # Format: /filter/region/filter_id/region_code/resolution_milliseconds
            # Resolution: 3600000 = stündlich, 900000 = 15-min
            resolution = 3600000  # Stündlich
            
            url = f"{self.BASE_URL}/{filter_id}/{region}/{filter_id}_{region}_hour_{start_ts}_{end_ts}.json"
            
            print(f"[API] URL: {url[:100]}...")
            print(f"[API] Sende Request...")
            
            response = requests.get(url, timeout=30)
            
            print(f"[API] Status Code: {response.status_code}")
            
            if response.status_code != 200:
                print(f"[ERROR] API-Fehler: {response.status_code}")
                print(f"[DEBUG] Response: {response.text[:500]}")
                return None
            
            data = response.json()
            
            if 'series' not in data:
                print(f"[ERROR] Unerwartetes Datenformat")
                print(f"[DEBUG] Keys: {data.keys()}")
                return None
            
            # Extrahiere Zeitreihe
            series = data['series']
            print(f"[DEBUG] Anzahl Datenpunkte in Response: {len(series)}")
            
            if not series:
                print(f"[WARNING] Keine Daten in Response")
                return None
            
            # Konvertiere zu DataFrame
            df = pd.DataFrame(series, columns=['timestamp_ms', 'value'])
            
            # Timestamp von Millisekunden zu datetime
            df['timestamp'] = pd.to_datetime(df['timestamp_ms'], unit='ms')
            
            # Spaltenname spezifisch machen
            column_name = self._get_column_name(data_type)
            df = df[['timestamp', 'value']].rename(columns={'value': column_name})
            
            print(f"[DEBUG] DataFrame Shape: {df.shape}")
            print(f"[DEBUG] Spaltenname: {column_name}")
            print(f"[DEBUG] Zeitraum: {df['timestamp'].min()} bis {df['timestamp'].max()}")
            
            # Zeige erste Zeilen
            print(f"\n[PREVIEW] Erste 3 Zeilen:")
            print(df.head(3))
            
            # Statistiken
            print(f"\n[STATS] {column_name}:")
            print(f"  Min: {df[column_name].min():.2f}")
            print(f"  Max: {df[column_name].max():.2f}")
            print(f"  Mean: {df[column_name].mean():.2f}")
            print(f"  Null-Werte: {df[column_name].isnull().sum()}")
            
            return df
            
        except requests.exceptions.Timeout:
            print(f"[ERROR] Timeout beim API-Aufruf")
            return None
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
