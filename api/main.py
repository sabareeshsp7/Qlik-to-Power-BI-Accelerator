from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from converters.dax import DaxConverter
from converters.backend import BackendConverter
from converters.viz import VizConverter
import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

app = FastAPI(title="Qlik to Power BI Accelerator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

dax_converter = DaxConverter()
backend_converter = BackendConverter()
viz_converter = VizConverter()

class ValidateModelRequest(BaseModel):
    script: str

class ConvertDaxRequest(BaseModel):
    expression: str

class BatchDaxRequest(BaseModel):
    csv_content: str

class BackendConvertRequest(BaseModel):
    script: str
    mode: str = "transformation"

@app.post("/api/dax/validate")
async def validate_model(request: ValidateModelRequest):
    result = dax_converter.validate_model(request.script)
    return JSONResponse({"result": result})

@app.post("/api/dax/convert")
async def convert_dax(request: ConvertDaxRequest):
    result = dax_converter.convert_single(request.expression)
    return JSONResponse({"dax": result})

@app.post("/api/dax/batch")
async def batch_convert(request: BatchDaxRequest):
    result = dax_converter.convert_batch(request.csv_content)
    return JSONResponse({"csv": result})

@app.post("/api/backend/convert")
async def convert_backend(request: BackendConvertRequest):
    result = backend_converter.convert_to_pyspark(request.script, request.mode)
    return JSONResponse(result)

@app.post("/api/viz/convert")
async def convert_viz(
    dashboard_name: str = Form(...),
    image: UploadFile = File(...)
):
    os.makedirs("outputs", exist_ok=True)
    temp_path = f"outputs/temp_{image.filename}"
    
    with open(temp_path, "wb") as f:
        content = await image.read()
        f.write(content)
    
    result = viz_converter.convert_dashboard(temp_path, dashboard_name)
    os.remove(temp_path)
    
    return JSONResponse(result)

@app.get("/health")
async def health():
    return {"status": "healthy"}
