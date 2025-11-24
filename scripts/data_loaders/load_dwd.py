"""
DWD Weather Data Loader - FUNKTIONIERENDE VERSION
Mit wetterdienst API und korrekter Slash-Syntax
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import yaml
from wetterdienst.provider.dwd.observation import DwdObservationRequest


class DWDLoader:
    """
    Lädt Wetterdaten von mehreren DWD-Stationen
    """
    
    def __init__(self, config_path=None):
        """Initialisierung mit Config-Datei"""
        print(f"\n{'='*60}")
        print(f"[INIT] DWD Loader initialisiert")
        print(f"{'='*60}")
        
        if config_path is None:
            script_dir = Path(__file__).parent.parent.parent
            config_path = script_dir / "config" / "model_config.yaml"
        
        print(f"[INFO] Config-Pfad: {config_path}")
        
        self.config = self._load_config(config_path)
        self.stations = self.config['weather_stations']
        self.start_date = self.config['timeframe']['start']
        self.end_date = self.config['timeframe']['end']
        
        print(f"[CONFIG] Zeitraum: {self.start_date} bis {self.end_date}")
        print(f"[CONFIG] Anzahl Stationen: {len(self.stations)}")
        
    def _load_config(self, config_path):
        """Lädt YAML-Config"""
        print(f"[INFO] Lade Config von: {config_path}")
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        print(f"[SUCCESS] Config geladen")
        return config
    
    def load_all_stations(self, save_raw=True):
        """
        Lädt Daten von allen konfigurierten Stationen
        """
        print(f"\n{'='*60}")
        print(f"[START] Lade Daten von {len(self.stations)} Station(en)")
        print(f"{'='*60}\n")
        
        all_station_data = []
        
        for station in self.stations:
            print(f"\n{'─'*60}")
            print(f"[STATION] Verarbeite: {station['name']} (ID: {station['id']})")
            print(f"{'─'*60}")
            
            try:
                df = self._load_single_station(
                    station_id=station['id'],
                    station_name=station['name']
                )
                
                if df is not None and not df.empty:
                    all_station_data.append(df)
                    print(f"[SUCCESS] ✅ {station['name']}: {len(df)} Datensätze geladen")
                else:
                    print(f"[WARNING] ⚠️ {station['name']}: Keine Daten verfügbar")
                    
            except Exception as e:
                print(f"[ERROR] ❌ Fehler bei {station['name']}: {str(e)}")
                import traceback
                print(traceback.format_exc())
                continue
        
        if not all_station_data:
            print(f"\n[ERROR] ❌ Keine Daten von keiner Station geladen!")
            return None
        
        print(f"\n{'='*60}")
        print(f"[MERGE] Kombiniere Daten von {len(all_station_data)} Station(en)")
        print(f"{'='*60}")
        
        # Merge über Zeitstempel
        combined_df = all_station_data[0]
        for df in all_station_data[1:]:
            combined_df = combined_df.merge(df, on='timestamp', how='outer', suffixes=('', '_dup'))
        
        combined_df = combined_df.sort_values('timestamp').reset_index(drop=True)
        
        # Validierung
        self._validate_dataframe(combined_df, "Kombinierter Datensatz")
        
        # Speichern
        if save_raw:
            script_dir = Path(__file__).parent.parent.parent
            output_path = script_dir / "data" / "raw" / "dwd_weather_raw.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            combined_df.to_csv(output_path, index=False)
            print(f"[SAVE] 💾 Daten gespeichert: {output_path}")
        
        print(f"\n[SUCCESS] ✅ Alle Stationen erfolgreich geladen!")
        return combined_df
    
    def _load_single_station(self, station_id, station_name):
        """
        Lädt Daten einer einzelnen Station
        FUNKTIONIERENDE SYNTAX: "hourly/parameter"
        """
        print(f"[INFO] Starte Download für Station {station_name}...")
        print(f"[DEBUG] Station-ID: {station_id}")
        print(f"[DEBUG] Zeitraum: {self.start_date} bis {self.end_date}")
        
        # Parameter die wir laden wollen - ALLE FUNKTIONIERENDEN!
        parameters_config = {
            "hourly/air_temperature": "temp",
            "hourly/wind": "wind",
            "hourly/sun": "solar",  # Wichtig für PV-Korrelation!
            "hourly/pressure": "pressure",
            "hourly/precipitation": "precip",
            # Optional (können bei Bedarf aktiviert werden):
            # "hourly/visibility": "visibility",
        }
        
        all_params_data = []
        
        for param_spec, short_name in parameters_config.items():
            print(f"\n[PARAM] Lade: {param_spec}")
            
            try:
                # Request erstellen mit SLASH-SYNTAX (funktioniert!)
                request = DwdObservationRequest(
                    parameters=param_spec,
                    start_date=self.start_date,
                    end_date=self.end_date
                )
                
                # Station filtern
                request = request.filter_by_station_id(station_id=station_id)
                
                print(f"  ⏳ Lade Daten von DWD...")
                
                # Daten abrufen
                values = request.values.all()
                df = values.df
                
                # WICHTIG: wetterdienst gibt Polars DataFrame zurück!
                # Konvertiere zu pandas
                if hasattr(df, 'to_pandas'):
                    df = df.to_pandas()
                
                if df is None or len(df) == 0:
                    print(f"  ⚠️ Keine Daten für {param_spec}")
                    continue
                
                print(f"  ✅ {len(df)} Zeilen geladen")
                print(f"  Spalten: {list(df.columns) if isinstance(df.columns, list) else df.columns.tolist()}")
                
                # Verarbeite DataFrame
                processed_df = self._process_parameter_data(df, short_name, station_name)
                
                if processed_df is not None:
                    all_params_data.append(processed_df)
                
            except Exception as e:
                print(f"  ❌ Fehler bei {param_spec}: {str(e)}")
                continue
        
        if not all_params_data:
            print(f"[WARNING] Keine Parameter erfolgreich geladen")
            return None
        
        # Kombiniere alle Parameter
        print(f"\n[MERGE] Kombiniere {len(all_params_data)} Parameter...")
        result_df = all_params_data[0]
        
        for df in all_params_data[1:]:
            result_df = result_df.merge(df, on='timestamp', how='outer')
        
        result_df = result_df.sort_values('timestamp').reset_index(drop=True)
        
        print(f"[DEBUG] Finale Shape: {result_df.shape}")
        print(f"[DEBUG] Spalten: {result_df.columns.tolist()}")
        print(f"\n[PREVIEW] Erste 3 Zeilen:")
        print(result_df.head(3))
        
        return result_df
    
    def _process_parameter_data(self, df, short_name, station_name):
        """
        Verarbeitet Daten eines einzelnen Parameters
        """
        try:
            # Finde Zeitstempel-Spalte
            time_col = None
            for col in ['date', 'datetime', 'timestamp']:
                if col in df.columns:
                    time_col = col
                    break
            
            if time_col is None:
                print(f"    ⚠️ Keine Zeitstempel-Spalte gefunden")
                return None
            
            # Erstelle timestamp
            df['timestamp'] = pd.to_datetime(df[time_col])
            
            # Finde Wert-Spalte (meist 'value' oder 'parameter')
            value_col = None
            if 'value' in df.columns:
                value_col = 'value'
            elif 'parameter' in df.columns:
                # Bei mehreren Parametern: pivot
                df_pivot = df.pivot_table(
                    index='timestamp',
                    columns='parameter',
                    values='value',
                    aggfunc='first'
                ).reset_index()
                
                # Umbenennen
                new_cols = {'timestamp': 'timestamp'}
                for col in df_pivot.columns:
                    if col != 'timestamp':
                        new_cols[col] = f"{short_name}_{station_name.lower()}"
                
                df_pivot.rename(columns=new_cols, inplace=True)
                return df_pivot
            
            if value_col is None:
                # Suche erste numerische Spalte
                for col in df.columns:
                    if col not in ['timestamp', time_col, 'station_id'] and pd.api.types.is_numeric_dtype(df[col]):
                        value_col = col
                        break
            
            if value_col is None:
                print(f"    ⚠️ Keine Wert-Spalte gefunden")
                return None
            
            # Erstelle finalen DataFrame
            result = pd.DataFrame({
                'timestamp': df['timestamp'],
                f"{short_name}_{station_name.lower()}": df[value_col]
            })
            
            return result
            
        except Exception as e:
            print(f"    ❌ Fehler beim Verarbeiten: {str(e)}")
            return None
    
    def _validate_dataframe(self, df, name="DataFrame"):
        """Validiert DataFrame"""
        print(f"\n{'─'*60}")
        print(f"[VALIDATION] Prüfe {name}")
        print(f"{'─'*60}")
        
        if df is None or df.empty:
            print(f"[ERROR] ❌ DataFrame ist None oder leer!")
            return False
        
        print(f"[INFO] ✅ Shape: {df.shape}")
        print(f"[INFO] ✅ Spalten: {df.columns.tolist()}")
        print(f"[INFO] ✅ Zeitraum: {df['timestamp'].min()} bis {df['timestamp'].max()}")
        
        # Null-Werte
        null_counts = df.isnull().sum()
        if null_counts.sum() > 0:
            print(f"\n[WARNING] ⚠️ Null-Werte:")
            for col, count in null_counts[null_counts > 0].items():
                pct = (count / len(df)) * 100
                print(f"  - {col}: {count} ({pct:.1f}%)")
        else:
            print(f"[INFO] ✅ Keine Null-Werte")
        
        print(f"\n[STATS] Statistiken:")
        print(df.describe())
        
        return True


if __name__ == "__main__":
    print("="*60)
    print("DWD LOADER TEST")
    print("="*60)
    
    loader = DWDLoader()
    df = loader.load_all_stations()
    
    if df is not None:
        print(f"\n{'='*60}")
        print(f"[FINAL] Erfolgreich geladen!")
        print(f"{'='*60}")
        print(f"Shape: {df.shape}")
        print(f"Spalten: {df.columns.tolist()}")
