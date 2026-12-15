import React,{useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";
type Doc={id:string;filename:string};
type Answer={answer:string;status:string;citations:{id:number;page:number;excerpt:string;score:number}[]};
function App(){
 const [key,setKey]=useState(""),[docs,setDocs]=useState<Doc[]>([]),[selected,setSelected]=useState("");
 const [file,setFile]=useState<File|null>(null),[question,setQuestion]=useState(""),[answer,setAnswer]=useState<Answer|null>(null);
 const [error,setError]=useState(""),[busy,setBusy]=useState(false),[connected,setConnected]=useState(false);
 async function api<T>(path:string,init:RequestInit={}):Promise<T>{
  const r=await fetch("/api"+path,{...init,headers:{Authorization:"Bearer "+key,...init.headers}});
  if(!r.ok)throw new Error("Request failed ("+r.status+")");
  return r.json();
 }
 async function run(fn:()=>Promise<void>){setBusy(true);setError("");try{await fn()}catch(e){setError(String(e))}finally{setBusy(false)}}
 async function refresh(){const rows=await api<Doc[]>("/documents");setDocs(rows);setSelected(s=>rows.some(d=>d.id===s)?s:rows[0]?.id||"");setConnected(true)}
 return <main><header><small>EKI / DOCUMENT INTELLIGENCE</small><h1>Knowledge workspace</h1><p>Ask questions against a selected document, with evidence.</p></header>
 <section><label>Access key<input type="password" value={key} disabled={busy||connected} onChange={e=>setKey(e.target.value)} autoComplete="off"/></label>
 <button disabled={busy||!key||connected} onClick={()=>run(refresh)}>Connect</button>
 <button disabled={busy||!connected} onClick={()=>{setKey("");setConnected(false);setDocs([]);setSelected("");setAnswer(null);setQuestion("");setFile(null)}}>Disconnect</button></section>
 {error&&<p role="alert">{error}</p>}
 {connected&&<div className="layout"><aside><h2>Documents</h2><input aria-label="PDF file" type="file" accept="application/pdf" onChange={e=>setFile(e.target.files?.[0]||null)}/>
 <button disabled={busy||!file} onClick={()=>run(async()=>{if(!file)return;const body=new FormData();body.append("file",file);const d=await api<{document_id:string}>("/documents",{method:"POST",body});await refresh();setSelected(d.document_id);setAnswer(null)})}>Upload PDF</button>
 <button disabled={busy} onClick={()=>run(refresh)}>Refresh</button>
 {docs.map(d=><button className={selected===d.id?"active":"doc"} key={d.id} disabled={busy} onClick={()=>{setSelected(d.id);setAnswer(null)}}>{d.filename}</button>)}</aside>
 <article><h2>{docs.find(d=>d.id===selected)?.filename||"Select a document"}</h2><label>Question<textarea value={question} maxLength={2000} onChange={e=>setQuestion(e.target.value)}/></label>
 <button disabled={busy||!selected||!question.trim()} onClick={()=>run(async()=>{setAnswer(null);setAnswer(await api<Answer>("/documents/"+selected+"/answer",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question})}))})}>Ask document</button>
 {busy&&<p role="status">Working…</p>}{answer&&<section><h3>Answer</h3><p className="answer">{answer.answer}</p><h3>Evidence</h3>{answer.citations.map(c=><details key={c.id}><summary>[{c.id}] Page {c.page}</summary><p>{c.excerpt}</p></details>)}</section>}</article></div>}</main>
}
createRoot(document.getElementById("root")!).render(<App/>);
