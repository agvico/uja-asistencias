import os
import shutil
from fastapi import FastAPI, UploadFile, File, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.utils import extraer_asistencia_emails, generar_csv_asistencia
import uuid
import json
from datetime import datetime

app = FastAPI(title="UJA Asistencias")

# Configuración de directorios
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
HISTORY_FILE = os.path.join(UPLOAD_DIR, "history.json")

os.makedirs(UPLOAD_DIR, exist_ok=True)

# Montar archivos estáticos
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

def get_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_to_history(item):
    history = get_history()
    # Insertar al principio para mostrar lo más reciente primero
    history.insert(0, item)
    # Limitar a los últimos 50 elementos
    history = history[:50]
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Solo se permiten archivos PDF")
    
    file_id = str(uuid.uuid4())
    pdf_path = os.path.join(UPLOAD_DIR, f"{file_id}.pdf")
    csv_path = os.path.join(UPLOAD_DIR, f"{file_id}.csv")
    
    try:
        with open(pdf_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        emails = extraer_asistencia_emails(pdf_path)
        
        if not emails:
            return {"success": False, "message": "No se encontraron correos en el PDF"}
            
        generar_csv_asistencia(emails, csv_path)
        
        # Guardar en el histórico
        history_item = {
            "id": file_id,
            "filename": file.filename,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "count": len(emails),
            "download_url": f"/download/{file_id}"
        }
        save_to_history(history_item)
        
        return {
            "success": True, 
            "filename": file.filename,
            "count": len(emails),
            "download_url": f"/download/{file_id}"
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
    finally:
        # Podríamos limpiar el PDF aquí, pero guardamos el CSV para descarga
        if os.path.exists(pdf_path):
            os.remove(pdf_path)

@app.get("/history")
async def fetch_history():
    return get_history()

@app.get("/download/{file_id}")
async def download_csv(file_id: str):
    csv_path = os.path.join(UPLOAD_DIR, f"{file_id}.csv")
    if os.path.exists(csv_path):
        return FileResponse(
            path=csv_path, 
            filename="asistencia_limpia.csv", 
            media_type="text/csv"
        )
    raise HTTPException(status_code=404, detail="Archivo no encontrado")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
