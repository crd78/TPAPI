from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.dependencies.deps import get_db, get_current_admin_user
from app.services.indicator_service import create_indicator
from app.schemas.indicator import IndicatorCreate
from app.ingestion.script import run_ingestion as run_ingestion_script
import csv
import codecs
from datetime import datetime
import subprocess
import sys

router = APIRouter()

@router.post("/csv")
async def ingest_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    try:
        csv_reader = csv.DictReader(codecs.iterdecode(file.file, 'utf-8'))
        count = 0
        for row in csv_reader:
            # Expected CSV format: source_id, zone_id, type, value, unit, timestamp
            indicator_in = IndicatorCreate(
                source_id=int(row['source_id']),
                zone_id=int(row['zone_id']),
                type=row['type'],
                value=float(row['value']),
                unit=row['unit'],
                timestamp=datetime.fromisoformat(row['timestamp']),
                meta_data={}
            )
            create_indicator(db, indicator_in)
            count += 1
        return {"message": f"Successfully ingested {count} indicators"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing CSV: {str(e)}")

@router.post("/run")
async def run_ingestion(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user)
):
    """
    Trigger data ingestion from external APIs (admin only)
    Runs the ingestion script in the background
    """
    def run_script():
        try:
            result = subprocess.run(
                [sys.executable, "-m", "app.ingestion.script"],
                capture_output=True,
                text=True,
                timeout=60
            )
            print("INGESTION OUTPUT:", result.stdout)
            if result.stderr:
                print("INGESTION ERRORS:", result.stderr)
        except Exception as e:
            print(f"Error running ingestion script: {e}")
    
    background_tasks.add_task(run_script)
    return {"message": "Ingestion started in background. Please wait 30-60 seconds for completion."}

@router.post("/trigger")
def trigger_ingestion(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user)
):
    """
    Déclenche manuellement l'ingestion de données depuis les sources externes.
    Nécessite les droits administrateur.
    """
    try:
        # Appeler la fonction d'ingestion
        run_ingestion_script()
        
        return {
            "status": "success",
            "message": "Ingestion des données lancée avec succès"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'ingestion: {str(e)}")

@router.get("/status")
def get_ingestion_status(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user)
):
    """
    Retourne le statut de la dernière ingestion.
    """
    return {
        "status": "ready",
        "message": "Le système d'ingestion est prêt"
    }
