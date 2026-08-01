import {configureStore,createSlice} from '@reduxjs/toolkit'
const blank={complaint_source:'Customer Email',customer_name:'',product_name:'',product_strength:'',batch_number:'',manufacturing_date:'',expiry_date:'',quantity_affected:'',complaint_type:'',complaint_date:'',description:'',initial_severity:'Medium',priority:'Normal',risk_rationale:''}
const slice=createSlice({name:'complaint',initialState:{form:blank,analysis:null,status:'idle',message:''},reducers:{setField:(s,a)=>{s.form[a.payload.key]=a.payload.value},setAnalysis:(s,a)=>{s.analysis=a.payload;s.form={...s.form,...a.payload.complaint,risk_rationale:a.payload.risk.rationale};s.status='ready'},setStatus:(s,a)=>{s.status=a.payload},setMessage:(s,a)=>{s.message=a.payload},reset:(s)=>Object.assign(s,{form:blank,analysis:null,status:'idle',message:''})}})
export const {setField,setAnalysis,setStatus,setMessage,reset}=slice.actions
export const store=configureStore({reducer:{complaint:slice.reducer}})
