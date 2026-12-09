import io
import re
import pytest
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from ragstudio.api import app
from ragstudio.core import DEMO, STRATEGIES, LESSONS, run_rag, Provider, Index, merge

client=TestClient(app)

@pytest.mark.parametrize('strategy',list(STRATEGIES))
def test_all_strategies(strategy):
    r=run_rag(DEMO,'What is the annual leave policy for employees?',strategy)
    assert r['answer'] and r['trace']
    assert '24 paid annual leave days' in r['answer'], (strategy,r['answer'])
    valid={s['id'] for s in r['sources']}
    assert set(re.findall(r'\[(D\d+-\d+|W\d+)\]',r['answer']))<=valid
    assert r['metrics']['cited']>=1

def test_metadata_and_routing():
    r=run_rag(DEMO,'category:Support What is the refund policy?','construction')
    assert r['sources'] and all(s['category']=='Support' for s in r['sources'])
    assert '14 calendar days' in r['answer']
    r=run_rag(DEMO,'How long do refunds take?','routing')
    assert r['route']=='Support'

def test_abstention_and_direct():
    assert not run_rag(DEMO,'Zyxwv qqqxyz blorptt','adaptive')['sources']
    assert run_rag([],'Hello','adaptive')['route']=='Direct'
    assert not run_rag([],'Unknown question','basic')['sources']

def test_rrf_calculation():
    ix=Index(DEMO,Provider()); a,b=ix.chunks[:2]
    rows=merge([[(a,.8),(b,.5)],[(b,.9)]],2,True)
    assert rows[0][0]==b and rows[0][1]==pytest.approx(1/62+1/61)

def test_api_and_compare():
    assert client.get('/').status_code==200
    assert client.get('/assets/app.js').status_code==200
    assert len(client.get('/api/config').json()['lessons'])==17
    data={'documents':DEMO,'question':'How many annual leave days?', 'strategy':'basic'}
    assert client.post('/api/ask',json=data).status_code==200
    response=client.post('/api/compare',json={**data,'strategies':['basic','fusion','adaptive']})
    assert response.status_code==200 and len(response.json()['results'])==3
    assert client.post('/api/ask',json={**data,'strategy':'bogus'}).status_code==400
    assert client.post('/api/ask',json={**data,'k':100}).status_code==422
    assert client.post('/api/extract',content=b'not a pdf').status_code==400

def test_pdf_empty():
    writer=PdfWriter();writer.add_blank_page(width=100,height=100);buf=io.BytesIO();writer.write(buf)
    assert client.post('/api/extract',content=buf.getvalue()).status_code==422

def test_user_docs():
    response=client.post('/api/ask',json={'documents':[{'name':'custom.txt','text':'Project Zephyr launches on 23 March. The release owner is Priya.','category':'Project'}],'question':'Who is the release owner?','strategy':'basic'})
    assert response.status_code==200 and 'Priya' in response.json()['answer']
    assert len(LESSONS)==17

def test_public_host_disables_paid_features(monkeypatch):
    monkeypatch.setenv('VERCEL','1')
    monkeypatch.setenv('OPENAI_API_KEY','test-placeholder')
    monkeypatch.setenv('TAVILY_API_KEY','test-placeholder')
    monkeypatch.setenv('ENABLE_COLBERT','true')
    cfg=client.get('/api/config').json()
    assert not cfg['openai'] and not cfg['web'] and not cfg['colbert']
    data={'documents':DEMO,'question':'Leave policy'}
    for extra in [{'provider':'openai'},{'allow_web':True},{'use_colbert':True}]:
        assert client.post('/api/ask',json={**data,**extra}).status_code==400

def test_chunk_limit_and_scope():
    docs=[{'name':'too many','text':'\n\n'.join(['tiny paragraph']*301)}]
    r=client.post('/api/ask',json={'documents':docs,'question':'tiny','strategy':'raptor'})
    assert r.status_code==400
    r=client.post('/api/ask',json={'documents':DEMO,'question':'category:Support refund policy','category':'People','strategy':'construction'})
    assert r.status_code==400

def test_deploy_entrypoint_and_headers():
    from app import app as vercel_app
    assert vercel_app is app
    r=client.get('/')
    assert r.status_code==200 and r.headers['X-Frame-Options']=='DENY'
    assert r.headers['Content-Security-Policy'].startswith("default-src 'self'")
    assert client.get('/assets/favicon.svg').status_code==200
    assert client.get('/api/health').json()=={'status':'ok'}


def test_v2_interface_contract():
    r=client.get('/')
    for key in ('beam-root','guide-root','historyView','sourceSearch','lessonProgress','motionToggle','exportAnswer'):
        assert f'id="{key}"' in r.text
    assert client.get('/assets/enhancements.js').status_code==200
    assert client.get('/assets/enhancements.css').status_code==200
    csp=r.headers['Content-Security-Policy']
    assert "script-src 'self';" in csp and "font-src 'self'" in csp
