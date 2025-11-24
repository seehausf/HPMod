"""
DWD Weather Data Loader
Lädt Wetterdaten von mehreren DWD-Stationen parallel
Mit ausführlichen Debug-Ausgaben für einfaches Troubleshooting
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import yaml
from wetterdienst import Settings
from wetterdienst.provider.dwd.observation import DwdObservationRequest

# Settings für wetterdienst
settings = Settings(ts_shape="long", ts_si_units=False)


class DWDLoader:
    """
    Lädt Wetterdaten von mehreren DWD-Stationen
    """
    
    def __init__(self, config_path="config/model_config.yaml"):
        """Initialisierung mit Config-Datei"""
        print(f"\n{'='*60}")
        print(f"[INIT] DWD Loader initialisiert")
        print(f"{'='*60}")
        
        self.config = self._load_config(config_path)
        self.stations = self.config['weather_stations']
        self.parameters = self.config['weather_parameters']
        self.start_date = self.config['timeframe']['start']
        self.end_date = self.config['timeframe']['end']
        self.resolution = self.config['timeframe']['resolution']
        
        print(f"[CONFIG] Zeitraum: {self.start_date} bis {self.end_date}")
        print(f"[CONFIG] Auflösung: {self.resolution}")
        print(f"[CONFIG] Anzahl Stationen: {len(self.stations)}")
        print(f"[CONFIG] Parameter: {self.parameters}")
        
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
        
        Returns:
            pd.DataFrame: Wide-Format mit Spalten wie temp_muenchen, wind_hamburg, etc.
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
                continue
        
        # Kombiniere alle Stationen
        if not all_station_data:
            print(f"\n[ERROR] ❌ Keine Daten von keiner Station geladen!")
            return None
        
        print(f"\n{'='*60}")
        print(f"[MERGE] Kombiniere Daten von {len(all_station_data)} Station(en)")
        print(f"{'='*60}")
        
        # Merge über Zeitstempel
        combined_df = all_station_data[0]
        for df in all_station_data[1:]:
            combined_df = combined_df.merge(
                df, 
                on='timestamp', 
                how='outer',
                suffixes=('', '_dup')
            )
        
        # Sortiere nach Zeit
        combined_df = combined_df.sort_values('timestamp').reset_index(drop=True)
        
        # Validierung
        self._validate_dataframe(combined_df, "Kombinierter Datensatz")
        
        # Speichern
        if save_raw:
            output_path = Path("data/raw/dwd_weather_raw.csv")
            combined_df.to_csv(output_path, index=False)
            print(f"[SAVE] 💾 Daten gespeichert: {output_path}")
        
        print(f"\n[SUCCESS] ✅ Alle Stationen erfolgreich geladen!")
        return combined_df
    
    def _load_single_station(self, station_id, station_name):
        """
        Lädt Daten einer einzelnen Station
        
        Returns:
            pd.DataFrame mit Spalten: timestamp, temp_<name>, wind_<name>, etc.
        """
        print(f"[INFO] Starte Download für Station {station_name}...")
        
        try:
            # DWD Request erstellen
            # Hinweis: Wir verwenden "hourly" resolution und "climate_summary" dataset
            request = DwdObservationRequest(
                parameter="climate_summary",  # Enthält Temp, Wind, Strahlung
                resolution="hourly",
                start_date=self.start_date,
                end_date=self.end_date,
                settings=settings
            ).filter_by_station_id(station_id=[station_id])
            
            print(f"[API] Rufe DWD-Daten ab...")
            
            # Daten abrufen
            stations = request.values.all()
            
            # In DataFrame konvertieren
            df_list = []
            for result in stations.df.itertuples():
                df_list.append({
                    'timestamp': result.date,
                    'parameter': result.parameter,
                    'value': result.value
                })
            
            if not df_list:
                print(f"[WARNING] Keine Daten für {station_name} verfügbar")
                return None
            
            df = pd.DataFrame(df_list)
            
            print(f"[DEBUG] Rohdaten Shape: {df.shape}")
            print(f"[DEBUG] Parameter gefunden: {df['parameter'].unique()}")
            
            # Pivot: Parameter als Spalten
            df_pivot = df.pivot_table(
                index='timestamp',
                columns='parameter',
                values='value',
                aggfunc='first'
            ).reset_index()
            
            # Spalten umbenennen: parameter_stationname
            new_columns = {'timestamp': 'timestamp'}
            for col in df_pivot.columns:
                if col != 'timestamp':
                    # Kürze Parameter-Namen
                    param_short = self._shorten_parameter_name(col)
                    new_columns[col] = f"{param_short}_{station_name.lower()}"
            
            df_pivot.rename(columns=new_columns, inplace=True)
            
            print(f"[DEBUG] Nach Pivot Shape: {df_pivot.shape}")
            print(f"[DEBUG] Spalten: {df_pivot.columns.tolist()}")
            print(f"[DEBUG] Zeitraum: {df_pivot['timestamp'].min()} bis {df_pivot['timestamp'].max()}")
            
            # Zeige erste Zeilen
            print(f"\n[PREVIEW] Erste 3 Zeilen:")
            print(df_pivot.head(3))
            
            return df_pivot
            
        except Exception as e:
            print(f"[ERROR] Exception beim Laden: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return None
    
    def _shorten_parameter_name(self, param):
        """Kürzt DWD-Parameternamen für bessere Lesbarkeit"""
        mapping = {
            'temperature_air_mean_200': 'temp',
            'temperature_air': 'temp',
            'wind_speed': 'wind',
            'radiation_global': 'solar',
            'radiation_sky_short_wave_diffuse': 'solar_diffuse',
            'precipitation_height': 'precip',
            'humidity': 'humidity'
        }
        
        for key, short in mapping.items():
            if key in param.lower():
                return short
        
        # Fallback: Erste 10 Zeichen
        return param[:10].lower()
    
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
    
    def get_available_stations(self):
        """Gibt Liste verfügbarer DWD-Stationen zurück"""
        print(f"\n[INFO] Suche verfügbare DWD-Stationen...")
        
        try:
            stations = DwdObservationRequest(
                parameter="climate_summary",
                resolution="hourly",
                period="recent"
            ).all()
            
            stations_df = stations.df
            print(f"[INFO] Gefundene Stationen: {len(stations_df)}")
            
            # Zeige Beispiele
            print(f"\n[PREVIEW] Beispiel-Stationen:")
            print(stations_df[['station_id', 'name', 'latitude', 'longitude']].head(10))
            
            return stations_df
            
        except Exception as e:
            print(f"[ERROR] Fehler beim Abrufen: {str(e)}")
            return None


# Test-Funktion
if __name__ == "__main__":
    print("="*60)
    print("DWD LOADER TEST")
    print("="*60)
    
    loader = DWDLoader()
    
    # Optional: Zeige verfügbare Stationen
    # loader.get_available_stations()
    
    # Lade konfigurierte Stationen
    df = loader.load_all_stations()
    
    if df is not None:
        print(f"\n{'='*60}")
        print(f"[FINAL] Erfolgreich geladen!")
        print(f"{'='*60}")
        print(f"Shape: {df.shape}")
        print(f"Spalten: {df.columns.tolist()}")
