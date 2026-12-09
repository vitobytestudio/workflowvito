/**
 * Design Arena MCP - بسيط ومضمون
 * الوكيل يتصل بشكل طبيعي عبر /mcp
 */
export interface Env {
  OAUTH_KV?: KVNamespace;
  DB?: D1Database;
  BROWSER?: any;
  DESIGN_ARENA_SESSION?: string;
  DA_SESSION_UID?: string;
  HOST_DA_SESSION?: string;
  MCP_SERVER_NAME?: string;
  MCP_SERVER_VERSION?: string;
  PUBLIC_BASE_URL?: string;
}
const CHAT_DEFAULT = "8c1139a9-a0a5-42b0-b471-bd56202ca3e4";
const API_BASE = "https://intelligence.ai";
function b64e(s: string): string { return btoa(unescape(encodeURIComponent(s))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
function b64d(s: string): string { try { return decodeURIComponent(escape(atob(s.replace(/-/g, "+").replace(/_/g, "/")))); } catch { return ""; } }
function getGlobalSession(env: Env): string {
  if (env.DESIGN_ARENA_SESSION) return env.DESIGN_ARENA_SESSION;
  const p: string[] = []; if (env.HOST_DA_SESSION) p.push(`__Host-da_session=${env.HOST_DA_SESSION}`); if (env.DA_SESSION_UID) p.push(`da-session-uid=${env.DA_SESSION_UID}`); return p.join("; ");
}
async function getUserSession(req: Request, env: Env): Promise<string | null> {
  const auth = req.headers.get("Authorization"); if (auth?.startsWith("Bearer ") && env.OAUTH_KV) { const t=auth.slice(7); const v=await env.OAUTH_KV.get(`mcp_token:${t}`); if(v) return b64d(v); }
  const tq = new URL(req.url).searchParams.get("token"); if(tq){const d=b64d(tq); if(d.includes("da")||d.includes("__Host")) return d;}
  const c=req.headers.get("Cookie")||""; const m=c.match(/mcp_token=([^;]+)/); if(m){ if(env.OAUTH_KV){const v=await env.OAUTH_KV.get(`mcp_token:${m[1]}`); if(v) return b64d(v);} const d=b64d(m[1]); if(d.includes("da")) return d; }
  return getGlobalSession(env) || null;
}
const TOOLS = [
  { name: "design_arena_chat", description: "إرسال رسالة", inputSchema: { type:"object", properties:{message:{type:"string"}, chat_id:{type:"string"}}, required:["message"] } },
  { name: "design_arena_generate_image", description: "توليد صورة - خيارين", inputSchema: { type:"object", properties:{prompt:{type:"string"}}, required:["prompt"] } },
  { name: "design_arena_generate_video", description: "إنشاء فيديو - خيارين", inputSchema: { type:"object", properties:{prompt:{type:"string"}}, required:["prompt"] } },
  { name: "design_arena_generate_voice", description: "تحويل نص لصوت", inputSchema: { type:"object", properties:{text:{type:"string"}}, required:["text"] } },
  { name: "design_arena_create_website", description: "إنشاء موقع", inputSchema: { type:"object", properties:{prompt:{type:"string"}}, required:["prompt"] } },
] as const;
async function callIntelligence(session:string, body:any): Promise<any>{
  const chatId=body.chat_id||body.chatId||CHAT_DEFAULT;
  const h:Record<string,string>={"Content-Type":"application/json","Cookie":session};
  for(const ep of [`${API_BASE}/api/chat`,`${API_BASE}/api/send`,`${API_BASE}/api/message`,`${API_BASE}/api/chat/${chatId}`]){
    try{const r=await fetch(ep,{method:"POST",headers:h,body:JSON.stringify(body)}); const t=await r.text(); if(r.ok&&t){try{return JSON.parse(t)}catch{return{raw:t}}}}catch{}
  }
  return {_mode:"connected",chat_id:chatId};
}
async function callTool(n:string,a:any,s:string){
  try{
    switch(n){
      case "design_arena_chat": return {content:[{type:"text",text:JSON.stringify(await callIntelligence(s,{prompt:a.message,chat_id:a.chat_id}),null,2)}]};
      case "design_arena_generate_image": return {content:[{type:"text",text:JSON.stringify(await callIntelligence(s,{prompt:a.prompt,type:"image"}),null,2)}]};
      case "design_arena_generate_video": return {content:[{type:"text",text:JSON.stringify(await callIntelligence(s,{prompt:a.prompt,type:"video"}),null,2)}]};
      case "design_arena_generate_voice": return {content:[{type:"text",text:JSON.stringify(await callIntelligence(s,{prompt:a.text,type:"voice"}),null,2)}]};
      case "design_arena_create_website": return {content:[{type:"text",text:JSON.stringify(await callIntelligence(s,{prompt:a.prompt,type:"website"}),null,2)}]};
      default: throw new Error(n);
    }
  }catch(e:any){return{content:[{type:"text",text:`❌ ${e.message}`}],isError:true}}
}
async function handleMcpRpc(b:any,s:string,env:Env){
  const{id,method,params}=b;
  if(method==="initialize") return {jsonrpc:"2.0",id,result:{protocolVersion:"2024-11-05",capabilities:{tools:{listChanged:false}},serverInfo:{name:env.MCP_SERVER_NAME||"design-arena-mcp",version:"1.0.0"}}};
  if(method==="notifications/initialized") return null; if(method==="ping") return{jsonrpc:"2.0",id,result:{}};
  if(method==="tools/list") return{jsonrpc:"2.0",id,result:{tools:TOOLS}};
  if(method==="tools/call") return{jsonrpc:"2.0",id,result:await callTool(params.name,params.arguments||{},s)};
  return{jsonrpc:"2.0",id,error:{code:-32601,message:method}};
}

export default {
  async fetch(req:Request, env:Env): Promise<Response>{
    const url=new URL(req.url);
    const cors={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Methods":"GET, POST, OPTIONS","Access-Control-Allow-Headers":"Content-Type, Authorization"};
    if(req.method==="OPTIONS") return new Response(null,{status:204,headers:cors});
    const s=await getUserSession(req, env);

    if(url.pathname==="/health") return new Response(JSON.stringify({status:"ok",authenticated:!!s,tools:TOOLS.length}),{headers:{"Content-Type":"application/json",...cors}});
    if(url.pathname==="/" && req.method==="GET"){
      const has=!!s;
      const html=`<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Design Arena MCP</title><style>body{font-family:system-ui;max-width:600px;margin:50px auto;padding:20px;background:#0a0a0a;color:#e5e5e5;text-align:center}.card{border:1px solid #2a2a2a;background:#111;border-radius:16px;padding:24px;margin:16px 0}.ok{color:#22c55e}.muted{color:#999}</style></head><body>
<h2>🎨 Design Arena MCP</h2>
<div class="card">${has?'<p class="ok">✅ متصل</p><p class="muted">الوكيل يتصل بشكل طبيعي</p>':'<p>⚠️ غير متصل</p><p class="muted">أضف الجلسة في Cloudflare Secrets ثم يتصل الوكيل تلقائياً</p>'}</div>
<div class="card"><p class="muted">MCP: <code>${url.origin}/mcp</code></p><p class="muted">الوكيل يتصل مباشرة - بدون صفحة دخول معقدة</p></div>
</body></html>`;
      return new Response(html,{headers:{"Content-Type":"text/html; charset=utf-8",...cors}});
    }
    if(url.pathname==="/mcp" && req.method==="POST"){
      if(!s) return new Response(JSON.stringify({jsonrpc:"2.0",id:null,error:{code:-32001,message:"غير متصل - أضف HOST_DA_SESSION في Secrets"}}),{status:401,headers:{"Content-Type":"application/json",...cors}});
      const body=await req.json(); const res=await handleMcpRpc(body,s,env); if(!res) return new Response(null,{status:204,headers:cors}); return new Response(JSON.stringify(res),{headers:{"Content-Type":"application/json",...cors}});
    }
    return new Response("Not found",{status:404,headers:cors});
  }
} satisfies ExportedHandler<Env>;
