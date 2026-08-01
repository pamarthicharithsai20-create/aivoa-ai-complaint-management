import os
from datetime import datetime
from fastapi import FastAPI, Depends, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, Text, DateTime, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session
from .graph import intake_graph

DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./aivoa_qms.db')
engine=create_engine(DATABASE_URL, connect_args={'check_same_thread':False} if DATABASE_URL.startswith('sqlite') else {})
SessionLocal=sessionmaker(bind=engine, autoflush=False)
class Base(DeclarativeBase): pass
class Complaint(Base):
    __tablename__='complaints'
    id: Mapped[int]=mapped_column(primary_key=True); complaint_number: Mapped[str]=mapped_column(String(40),unique=True)
    customer_name: Mapped[str]=mapped_column(String(200),default=''); product_name: Mapped[str]=mapped_column(String(200),default=''); batch_number: Mapped[str]=mapped_column(String(100),default='')
    complaint_type: Mapped[str]=mapped_column(String(100),default=''); severity: Mapped[str]=mapped_column(String(30),default='Medium'); priority: Mapped[str]=mapped_column(String(30),default='Normal')
    description: Mapped[str]=mapped_column(Text,default=''); risk_rationale: Mapped[str]=mapped_column(Text,default=''); status: Mapped[str]=mapped_column(String(50),default='Pending Triage'); created_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class ComplaintInput(BaseModel):
    complaint_source:str='Customer Email'; customer_name:str=''; product_name:str=''; product_strength:str=''; batch_number:str=''; manufacturing_date:str=''; expiry_date:str=''; quantity_affected:str=''; complaint_type:str=''; complaint_date:str=''; description:str=''; initial_severity:str='Medium'; priority:str='Normal'; risk_rationale:str=''
class Risk(BaseModel): score:int=Field(ge=1,le=10); classification:str; rationale:str; immediate_actions:list[str]=[]; capa_recommendation:str=''
class Analysis(BaseModel): complaint:ComplaintInput; risk:Risk; completeness:list[str]; possible_duplicate:str|None=None; summary:str; mode:str
app=FastAPI(title='AIVOA QMS Complaint API')
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173').split(','),allow_methods=['*'],allow_headers=['*'],allow_credentials=True)
@app.on_event('startup')
def startup(): Base.metadata.create_all(engine)
def db():
    session=SessionLocal()
    try: yield session
    finally: session.close()
@app.get('/api/health')
def health(): return {'status':'ok','ai_mode':'Groq' if os.getenv('GROQ_API_KEY') else 'Offline demo'}
@app.post('/api/analyze',response_model=Analysis)
async def analyze(text:str=Form(''),file:UploadFile|None=File(None),session:Session=Depends(db)):
    source=text.strip()
    if not source and file: source=file.file.read().decode('utf-8',errors='ignore')
    if len(source)<10: raise HTTPException(400,'Paste a complaint or upload a UTF-8 text/email document.')
    result=intake_graph.invoke({'text':source}); batch=result['complaint'].get('batch_number',''); duplicate=session.scalar(select(Complaint).where(Complaint.batch_number==batch)) if batch else None
    return {**result,'possible_duplicate':duplicate.complaint_number if duplicate else None}
@app.post('/api/complaints',status_code=201)
def save(data:ComplaintInput,session:Session=Depends(db)):
    number=f'CC-{datetime.utcnow():%Y%m%d}-{session.query(Complaint).count()+1:04d}'
    row=Complaint(complaint_number=number,customer_name=data.customer_name,product_name=data.product_name,batch_number=data.batch_number,complaint_type=data.complaint_type,severity=data.initial_severity,priority=data.priority,description=data.description,risk_rationale=data.risk_rationale)
    session.add(row); session.commit(); session.refresh(row); return serialize(row)
@app.get('/api/complaints')
def complaints(session:Session=Depends(db)): return [serialize(x) for x in session.scalars(select(Complaint).order_by(Complaint.created_at.desc()).limit(10))]
def serialize(x): return {k:getattr(x,k) for k in ['complaint_number','customer_name','product_name','batch_number','complaint_type','severity','priority','description','risk_rationale','status']} | {'created_at':x.created_at.isoformat()}
