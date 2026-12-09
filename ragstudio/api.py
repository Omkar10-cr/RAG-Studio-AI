"""FastAPI boundary. No documents or secrets are stored on the server."""
import os, io, time, re
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .core import DEMO, LESSONS, STRATEGIES, Provider, Index, run_rag

app=FastAPI(title='RAG Studio AI',version='1.0.0',docs_url='/api/docs',redoc_url=None,openapi_url='/api/openapi.json')
ROOT=Path(__file__).resolve().parents[1]
MAX_TEXT=100_000
MAX_BYTES=4_000_000

def external_enabled(key):
    # Public Vercel demos deliberately avoid exposing paid model credentials.
    return not os.getenv("VERCEL") and bool(os.getenv(key))
class Document(BaseModel):
    name:str=Field(min_length=1,max_length=180)
    category:str=Field(default='General',min_length=1,max_length=80)
    text:str=Field(min_length=1,max_length=MAX_TEXT)
class Query(BaseModel):
    documents:list[Document]=Field(default_factory=list,max_length=20)
    question:str=Field(min_length=1,max_length=1000)
    strategy:str='adaptive'
    provider:Literal['offline','openai']='offline'
    k:int=Field(default=4,ge=1,le=8)
    category:str=Field(default='',max_length=80)
    source:str=Field(default='',max_length=180)
    allow_web:bool=False
    use_colbert:bool=False
class Compare(Query):
    strategies:list[str]=Field(default_factory=lambda:['basic','fusion','adaptive'],min_length=2,max_length=4)

def validated(req):
    docs=[d.model_dump() for d in req.documents if d.text.strip()]
    if sum(len(d['text']) for d in docs)>MAX_TEXT:raise HTTPException(413,'Workspace exceeds 100,000 characters.')
    if not req.question.strip():raise HTTPException(400,'Enter a question.')
    if req.strategy not in STRATEGIES:raise HTTPException(400,'Unknown strategy.')
    if req.provider=='openai' and not external_enabled('OPENAI_API_KEY'):raise HTTPException(400,'Set OPENAI_API_KEY on the server first.')
    if req.use_colbert and (os.getenv('VERCEL') or os.getenv('ENABLE_COLBERT','').lower()!='true'):raise HTTPException(400,'Neural ColBERT is not enabled on the server.')
    if req.allow_web and not external_enabled('TAVILY_API_KEY'):raise HTTPException(400,'External web search is disabled on this host.')
    return docs

def invoke(req,docs,strategy,provider=None,index=None):
    try:return run_rag(docs,req.question.strip(),strategy,req.provider,req.k,req.category,req.source,req.allow_web,req.use_colbert,provider,index)
    except ValueError as e:raise HTTPException(400,str(e)) from e
    except ImportError as e:raise HTTPException(400,'Optional model dependencies are not installed.') from e
    except Exception as e:
        # Avoid leaking provider errors, request content or credentials.
        raise HTTPException(502,'Model or retrieval service failed. Check server setup, quota and network access.') from e

@app.get('/api/config')
def config():return {'strategies':STRATEGIES,'lessons':[{'title':a,'time':b,'strategy':c,'description':d} for a,b,c,d in LESSONS],'openai':external_enabled('OPENAI_API_KEY'),'web':external_enabled('TAVILY_API_KEY'),'colbert':not os.getenv('VERCEL') and os.getenv('ENABLE_COLBERT','').lower()=='true','max_text':MAX_TEXT}
@app.get('/api/demo')
def demo():return {'documents':DEMO}
@app.get('/api/health')
def health():return {'status':'ok'}
@app.post('/api/ask')
def ask(req:Query):return invoke(req,validated(req),req.strategy)
@app.post('/api/compare')
def compare(req:Compare):
    docs=validated(req)
    if any(s not in STRATEGIES for s in req.strategies):raise HTTPException(400,'Unknown comparison strategy.')
    t=time.perf_counter()
    try:provider=Provider(req.provider); index=Index(docs,provider)
    except ValueError as e:raise HTTPException(400,str(e)) from e
    except Exception as e:raise HTTPException(502,'Index creation failed. Check model setup.') from e
    index_ms=round((time.perf_counter()-t)*1000)
    return {'results':[invoke(req,docs,s,provider,index) for s in dict.fromkeys(req.strategies)],'index_ms':index_ms,'note':'Shared index and embedding cache; timing is not a controlled benchmark.'}
@app.post('/api/extract')
async def extract(request:Request):
    raw=bytearray()
    async for part in request.stream():
        raw.extend(part)
        if len(raw)>MAX_BYTES:raise HTTPException(413,'Maximum PDF size is 4 MB.')
    if not raw.startswith(b'%PDF-'):raise HTTPException(400,'Expected a PDF file.')
    try:
        from pypdf import PdfReader
        reader=PdfReader(io.BytesIO(raw))
        if reader.is_encrypted:raise HTTPException(400,'Encrypted PDFs are not supported.')
        if len(reader.pages)>100:raise HTTPException(413,'Maximum PDF length is 100 pages.')
        texts=[]; total=0
        for i,page in enumerate(reader.pages,1):
            content=(page.extract_text() or '').strip()
            if content:
                txt=f'Page {i}\n{content}'; total+=len(txt); texts.append(txt)
                if total>MAX_TEXT:raise HTTPException(413,'PDF text exceeds workspace limit.')
        text='\n\n'.join(texts)
        if not text.strip():raise HTTPException(422,'No selectable text found. Scanned PDFs require OCR, which is not included.')
        return {'text':text,'pages':len(reader.pages)}
    except HTTPException:raise
    except Exception as e:raise HTTPException(400,'Could not read this PDF.') from e

@app.middleware('http')
async def safe_headers(request,call_next):
    if request.method=='POST' and request.url.path!='/api/extract':
        length=request.headers.get('content-length')
        if length and length.isdigit() and int(length)>1_500_000:return JSONResponse({'detail':'Request too large.'},status_code=413)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Permissions-Policy']='camera=(), microphone=(), geolocation=()'
    if not request.url.path.startswith('/api/docs'):
        response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: https://fonts.gstatic.com; img-src 'self' data: https://kedhar-components.pages.dev; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    if request.url.path.startswith('/api/'):response.headers['Cache-Control']='no-store'
    return response

if (ROOT/'public').exists():
    app.mount('/assets',StaticFiles(directory=ROOT/'public'/'assets'),name='assets')
    @app.get('/')
    def home():return FileResponse(ROOT/'public'/'index.html')
