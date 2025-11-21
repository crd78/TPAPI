from datetime import datetime
from typing import List, Dict, Any, Tuple
from app.services.indicator_service import create_indicator
from app.schemas.indicator import IndicatorCreate
from app.models.source import Source
from app.models.zone import Zone
import httpx
import traceback
from dotenv import load_dotenv
import os
import requests
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.indicator import Indicator

# Charge explicitement app/core/.env
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), "core", ".env"))

DEFAULT_COORDS = (48.8566, 2.3522)  # Paris

def get_or_create_source(db: Session, name: str, source_type: str = "API", url: str = None):
    """Get or create a data source"""
    source = db.query(Source).filter(Source.name == name).first()
    if not source:
        source = Source(name=name, source_type=source_type, url=url)
        db.add(source)
        db.commit()
        db.refresh(source)
    return source

def fetch_open_meteo_data(db: Session, latitude: float = 48.8566, longitude: float = 2.3522):
    """Récupère les données depuis Open-Meteo"""
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,ozone"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Récupérer ou créer la source
        source = get_or_create_source(db, "Open-Meteo", "API", url)
        
        indicators_created = 0
        
        # Insérer les données
        if "hourly" in data:
            times = data["hourly"]["time"]
            
            for i, timestamp in enumerate(times[:24]):  # Dernières 24h
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                
                # PM10
                if data["hourly"]["pm10"][i] is not None:
                    indicator = Indicator(
                        type="pm10",
                        value=data["hourly"]["pm10"][i],
                        unit="μg/m³",
                        timestamp=dt,
                        source_id=source.id,
                        meta_data={"source": "Open-Meteo"}
                    )
                    db.add(indicator)
                    indicators_created += 1
                
                # PM2.5
                if data["hourly"]["pm2_5"][i] is not None:
                    indicator = Indicator(
                        type="pm2_5",
                        value=data["hourly"]["pm2_5"][i],
                        unit="μg/m³",
                        timestamp=dt,
                        source_id=source.id,
                        meta_data={"source": "Open-Meteo"}
                    )
                    db.add(indicator)
                    indicators_created += 1
        
        db.commit()
        print(f"✅ Open-Meteo: {indicators_created} indicateurs créés")
        return indicators_created
    
    except Exception as e:
        print(f"❌ Erreur Open-Meteo: {e}")
        db.rollback()
        return 0

def fetch_openweather_data(db: Session, latitude: float = 48.8566, longitude: float = 2.3522):
    """Récupère les données depuis OpenWeather"""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        print("⚠️ Pas de clé API OpenWeather configurée")
        return 0
    
    url = "http://api.openweathermap.org/data/2.5/air_pollution"
    params = {
        "lat": latitude,
        "lon": longitude,
        "appid": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Récupérer ou créer la source
        source = get_or_create_source(db, "OpenWeather", "API", url)
        
        indicators_created = 0
        
        if "list" in data and len(data["list"]) > 0:
            for item in data["list"]:
                dt = datetime.fromtimestamp(item["dt"])
                components = item["components"]
                
                # Tous les composants
                for comp_name, comp_value in components.items():
                    if comp_value is not None:
                        indicator = Indicator(
                            type=comp_name,
                            value=float(comp_value),
                            unit="μg/m³",
                            timestamp=dt,
                            source_id=source.id,
                            meta_data={"source": "OpenWeather", "aqi": item.get("main", {}).get("aqi")}
                        )
                        db.add(indicator)
                        indicators_created += 1
        
        db.commit()
        print(f"✅ OpenWeather: {indicators_created} indicateurs créés")
        return indicators_created
    
    except Exception as e:
        print(f"❌ Erreur OpenWeather: {e}")
        db.rollback()
        return 0

def run_ingestion():
    """Main ingestion function"""
    db = SessionLocal()
    try:
        print("=" * 50)
        print("🚀 Démarrage de l'ingestion des données...")
        print("=" * 50)
        
        total_openmeteo = fetch_open_meteo_data(db)
        total_openweather = fetch_openweather_data(db)
        
        total = total_openmeteo + total_openweather
        
        print("=" * 50)
        print(f"✅ Ingestion terminée: {total} indicateurs au total")
        print(f"  📊 Open-Meteo: {total_openmeteo}")
        print(f"  📊 OpenWeather: {total_openweather}")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Erreur durant l'ingestion: {e}")
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    run_ingestion()