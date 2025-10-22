import os
import subprocess
import uuid
from fastapi import FastAPI, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("/tmp/latex_jobs", exist_ok=True)
app.mount("/files", StaticFiles(directory="/tmp/latex_jobs"), name="files")

@app.post("/compile")
async def compile_latex(code: str = Form(...)):
    job_id = str(uuid.uuid4())
    workdir = f"/tmp/latex_jobs/{job_id}"
    os.makedirs(workdir, exist_ok=True)

    tex_file = os.path.join(workdir, "main.tex")
    with open(tex_file, "w") as f:
        f.write(code)

    result = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-synctex=1", "main.tex"],
        cwd=workdir,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return JSONResponse({"error": "Compilation failed", "log": result.stderr}, status_code=400)

    return {
        "pdf_url": f"/files/{job_id}/main.pdf",
        "synctex_url": f"/files/{job_id}/main.synctex.gz"
    }
