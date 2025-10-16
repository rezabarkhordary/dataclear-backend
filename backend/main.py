from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
import uuid, os, asyncio
from workers import process_file_job

app = FastAPI()
UPLOAD_DIR = '/tmp/dataclear_uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

jobs = {}

@app.post('/upload')
async def upload(file: UploadFile = File(...), email: str = Form(None)):
    job_id = str(uuid.uuid4())
    path = os.path.join(UPLOAD_DIR, job_id + '_' + file.filename)
    with open(path, 'wb') as f:
        content = await file.read()
        f.write(content)
    jobs[job_id] = {'status':'queued', 'path':path, 'result':None}
    asyncio.create_task(process_and_store(job_id))
    return JSONResponse({'job_id': job_id})

async def process_and_store(job_id):
    jobs[job_id]['status']='processing'
    try:
        out_path = await process_file_job(jobs[job_id]['path'])
        jobs[job_id]['status'] = 'done'
        jobs[job_id]['result'] = out_path
    except Exception as e:
        jobs[job_id]['status']='error'
        jobs[job_id]['result']=str(e)

@app.get('/status/{job_id}')
def status(job_id: str):
    return jobs.get(job_id, {'status':'notfound'})

@app.get('/download/{job_id}')
def download(job_id: str):
    j = jobs.get(job_id)
    if not j or j['status']!='done':
        return JSONResponse({'detail':'not ready'}, status_code=404)
    return FileResponse(j['result'], media_type='text/csv', filename=os.path.basename(j['result']))
