import os, re
from typing import TypedDict
from langgraph.graph import StateGraph, END
try:
    from langchain_groq import ChatGroq
except ImportError:
    ChatGroq = None

class IntakeState(TypedDict, total=False):
    text: str
    complaint: dict
    risk: dict
    completeness: list[str]
    summary: str
    mode: str

def demo_extract(text: str) -> dict:
    def get(pattern, default):
        match = re.search(pattern, text, re.I)
        return match.group(1).strip(' .,') if match else default
    lower = text.lower()
    severity = 'Critical' if any(x in lower for x in ['patient', 'adverse event', 'hospital']) else ('High' if any(x in lower for x in ['leak', 'broken', 'contamin', 'wrong']) else 'Medium')
    return {
      'complaint_source':'Customer Email', 'customer_name':get(r'(?:customer|from|hospital|distributor)\s*[:\-]?\s*([^\n,]+)', 'MedCare Distributors'),
      'product_name':get(r'product(?: name)?\s*[:\-]?\s*([^\n,]+)', 'Amoxicillin Capsules 500 mg'), 'product_strength':'500 mg',
      'batch_number':get(r'batch(?:/lot)?(?: number)?\s*[:#\-]?\s*([A-Z0-9\-]+)', 'AMX-24-081'), 'manufacturing_date':'2024-08-01', 'expiry_date':'2026-07-31',
      'quantity_affected':'24 packs', 'complaint_type':'Packaging Defect' if any(x in lower for x in ['blister','pack','seal','carton']) else 'Product Quality',
      'complaint_date':'2026-08-01', 'description':text[:1200], 'initial_severity':severity, 'priority':'Urgent' if severity=='Critical' else ('High' if severity=='High' else 'Normal')}

def extract(state: IntakeState):
    key = os.getenv('GROQ_API_KEY', '')
    if key and ChatGroq:
        try:
            llm = ChatGroq(model=os.getenv('GROQ_MODEL','gemma2-9b-it'), api_key=key, temperature=0)
            prompt = 'Extract pharmaceutical customer complaint into JSON only. Keys: complaint_source,customer_name,product_name,product_strength,batch_number,manufacturing_date,expiry_date,quantity_affected,complaint_type,complaint_date,description,initial_severity,priority. Do not invent data. Text:\n' + state['text']
            import json
            data = json.loads(llm.invoke(prompt).content.replace('```json','').replace('```','').strip())
            return {'complaint':data, 'mode':'Groq gemma2-9b-it'}
        except Exception:
            pass
    return {'complaint':demo_extract(state['text']), 'mode':'Offline demo fallback'}

def assess_risk(state: IntakeState):
    c = state['complaint']; level = c.get('initial_severity','Medium'); score={'Low':2,'Medium':5,'High':7,'Critical':9}.get(level,5)
    actions=['QA to triage and document the complaint within one business day.', 'Retain sample, correspondence, and supporting photographs.']
    if level in ('High','Critical'): actions.insert(0,'Place the potentially affected batch on QA hold pending investigation.')
    return {'risk':{'score':score,'classification':level,'rationale':f'Preliminary {level.lower()} risk based on complaint type. Final disposition requires QA review.', 'immediate_actions':actions, 'capa_recommendation':'Trend recurrence and initiate CAPA if a systemic cause is confirmed.'}}

def complete(state: IntakeState):
    c=state['complaint']; required={'customer_name':'Customer name','product_name':'Product name','batch_number':'Batch / lot number','description':'Detailed description'}
    missing=[label for key,label in required.items() if not c.get(key)]
    return {'completeness':missing,'summary':f"{c.get('complaint_type','Complaint')} for {c.get('product_name','unspecified product')}, batch {c.get('batch_number','not supplied')}."}

workflow=StateGraph(IntakeState); workflow.add_node('extract',extract); workflow.add_node('assess_risk',assess_risk); workflow.add_node('complete',complete); workflow.set_entry_point('extract'); workflow.add_edge('extract','assess_risk'); workflow.add_edge('assess_risk','complete'); workflow.add_edge('complete',END)
intake_graph=workflow.compile()

