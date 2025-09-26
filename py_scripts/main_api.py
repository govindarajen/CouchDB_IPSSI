from fastapi import FastAPI, HTTPException, UploadFile, File
from typing import List, Dict
from py_scripts.crud import crud_operations
import shutil
import os

# Import de tes modules
from py_scripts.crud import crud_operations
from py_scripts.data_loader import data_loader
from py_scripts.couchdb_manager import couchdb_manager

app = FastAPI(title="CouchDB API - Projet scolaire")

# --- ROUTES DE SANTÉ ---
@app.get("/")
def root():
    return {"message": "Bienvenue dans l’API CouchDB 🎉"}

@app.get("/health")
def health_check():
    return couchdb_manager.health_check()


# --- ROUTES CRUD ---
@app.post("/documents")
def create_document(document: Dict):
    result = crud_operations.create_document(document)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result)
    return result

@app.get("/documents/{doc_id}")
def read_document(doc_id: str):
    doc = crud_operations.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document non trouvé")
    return doc

@app.get("/documents")
def read_all_documents(limit: int = 50):
    return crud_operations.get_all_documents(limit=limit)

@app.put("/documents/{doc_id}")
def update_document(doc_id: str, updates: Dict):
    result = crud_operations.update_document(doc_id, updates)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result)
    return result

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    result = crud_operations.delete_document(doc_id)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result)
    return result


# --- ROUTES IMPORT ---
@app.post("/import/csv")
def import_csv(file: UploadFile = File(...)):
    try:
        # Sauvegarder temporairement
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = data_loader.load_csv_file(temp_path)
        os.remove(temp_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/import/json")
def import_json(file: UploadFile = File(...)):
    try:
        # Sauvegarder temporairement
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = data_loader.load_json_file(temp_path)
        os.remove(temp_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- ROUTE STATISTIQUES ---
@app.get("/stats")
def get_stats():
    return data_loader.get_load_statistics()
from fastapi import FastAPI, HTTPException, UploadFile, File
from typing import List, Dict
import shutil
import os

# Import de tes modules
from py_scripts.crud import crud_operations
from py_scripts.data_loader import data_loader
from py_scripts.couchdb_manager import couchdb_manager

app = FastAPI(title="CouchDB API - Projet scolaire")

# --- ROUTES DE SANTÉ ---
@app.get("/")
def root():
    return {"message": "Bienvenue dans l’API CouchDB 🎉"}

@app.get("/health")
def health_check():
    return couchdb_manager.health_check()


# --- ROUTES CRUD ---
@app.post("/documents")
def create_document(document: Dict):
    result = crud_operations.create_document(document)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result)
    return result

@app.get("/documents/{doc_id}")
def read_document(doc_id: str):
    doc = crud_operations.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document non trouvé")
    return doc

@app.get("/documents")
def read_all_documents(limit: int = 50):
    return crud_operations.get_all_documents(limit=limit)

@app.put("/documents/{doc_id}")
def update_document(doc_id: str, updates: Dict):
    result = crud_operations.update_document(doc_id, updates)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result)
    return result

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    result = crud_operations.delete_document(doc_id)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result)
    return result


# --- ROUTES IMPORT ---
@app.post("/import/csv")
def import_csv(file: UploadFile = File(...)):
    try:
        # Sauvegarder temporairement
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = data_loader.load_csv_file(temp_path)
        os.remove(temp_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/import/json")
def import_json(file: UploadFile = File(...)):
    try:
        # Sauvegarder temporairement
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = data_loader.load_json_file(temp_path)
        os.remove(temp_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- ROUTE STATISTIQUES ---
@app.get("/stats")
def get_stats():
    return data_loader.get_load_statistics()
