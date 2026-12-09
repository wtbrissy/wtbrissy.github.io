// GitHub App OAuth exchange. Deploy as a Cloudflare Worker module.
// Bind GITHUB_CLIENT_ID as Text and GITHUB_CLIENT_SECRET as Secret.
// No private key, refresh token storage or database required.
const SITE='https://winstonliang.com';
const CALLBACK=SITE+'/admin/';
const OWNER_ID=118956065;
const REPO_ID='1488376594';
const VERSION='2.2';
const headers={'Cache-Control':'no-store','Content-Type':'application/json; charset=utf-8','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Vary':'Origin'};
function response(request,data,status=200){const h={...headers};if(request.headers.get('Origin')===SITE){h['Access-Control-Allow-Origin']=SITE;h['Access-Control-Allow-Methods']='GET, POST, OPTIONS';h['Access-Control-Allow-Headers']='Content-Type'}return new Response(JSON.stringify(data),{status,headers:h})}
function ready(env){return Boolean(env.GITHUB_CLIENT_ID&&env.GITHUB_CLIENT_SECRET)}
export default {async fetch(request,env){
  const p=new URL(request.url).pathname;
  if(p==='/'&&request.method==='GET')return response(request,{service:'Winston Liang GitHub authorization',configured:ready(env),version:VERSION});
  if(request.headers.get('Origin')!==SITE)return response(request,{error:'Origin not allowed'},403);
  if(request.method==='OPTIONS'&&['/config','/exchange'].includes(p))return response(request,{},200);
  if(!ready(env))return response(request,{error:'Worker credentials not configured'},503);
  if(p==='/config'&&request.method==='GET')return response(request,{client_id:env.GITHUB_CLIENT_ID});
  if(p!=='/exchange'||request.method!=='POST')return response(request,{error:'Not found'},404);
  let stage='request-validation';
  try{
    if(!(request.headers.get('Content-Type')||'').startsWith('application/json'))return response(request,{error:'Invalid request format'},415);
    const raw=await request.text();
    if(raw.length>2048)return response(request,{error:'Request too large'},413);
    const {code,code_verifier}=JSON.parse(raw);
    if(typeof code!=='string'||!/^[A-Za-z0-9_-]{1,256}$/.test(code)||typeof code_verifier!=='string'||!/^[A-Za-z0-9._~-]{43,128}$/.test(code_verifier))return response(request,{error:'Invalid authorization code or verifier'},400);
    stage='token-exchange';
    const r=await fetch('https://github.com/login/oauth/access_token',{method:'POST',headers:{Accept:'application/json','Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({client_id:env.GITHUB_CLIENT_ID.trim(),client_secret:env.GITHUB_CLIENT_SECRET.trim(),code,code_verifier,redirect_uri:CALLBACK,repository_id:REPO_ID}).toString(),redirect:'manual'});
    if(r.status>=300&&r.status<400)return response(request,{error:'OAuth token exchange returned an unexpected redirect (HTTP '+r.status+')'},502);
    const t=await r.json();
    if(!r.ok||t.error||typeof t.access_token!=='string'||!t.access_token.startsWith('ghu_')){const known=['incorrect_client_credentials','redirect_uri_mismatch','bad_verification_code','bad_code_verifier','unverified_user_email','access_denied'];const reason=known.includes(t.error)?t.error:'HTTP '+r.status;return response(request,{error:'GitHub token exchange failed: '+reason},401);}
    const h={Authorization:'Bearer '+t.access_token,Accept:'application/vnd.github+json','User-Agent':'WinstonWebsiteAdmin','X-GitHub-Api-Version':'2022-11-28'};
    stage='account-verification';
    const u=await fetch('https://api.github.com/user',{headers:h,redirect:'manual'});
    if(u.status>=300&&u.status<400)return response(request,{error:'GitHub account verification returned unexpected redirect (HTTP '+u.status+')'},502);
    if(!u.ok)return response(request,{error:'GitHub account verification failed (HTTP '+u.status+')'},403);
    const who=await u.json();
    if(!u.ok||who.id!==OWNER_ID||String(who.login).toLowerCase()!=='wtbrissy')return response(request,{error:'Administrator account required'},403);
    // Require the intended GitHub App installation to actually expose the site repo.
    stage='installation-verification';
    const ir=await fetch('https://api.github.com/user/installations?per_page=100',{headers:h,redirect:'manual'});
    if(ir.status>=300&&ir.status<400)return response(request,{error:'GitHub installation verification returned unexpected redirect (HTTP '+ir.status+')'},502);
    if(!ir.ok)return response(request,{error:'GitHub installation verification failed (HTTP '+ir.status+')'},403);
    const installations=await ir.json();
    if(!ir.ok||!Array.isArray(installations.installations))return response(request,{error:'GitHub App installation not available'},403);
    let permitted=false;
    for(const i of installations.installations.filter(x=>x.app_id===6116021&&x.account?.id===OWNER_ID)){
      stage='repository-verification';
      const rr=await fetch('https://api.github.com/user/installations/'+Number(i.id)+'/repositories?per_page=100',{headers:h,redirect:'manual'});
      if(rr.status>=300&&rr.status<400)return response(request,{error:'GitHub repository verification returned unexpected redirect (HTTP '+rr.status+')'},502);
      if(!rr.ok)return response(request,{error:'GitHub repository verification failed (HTTP '+rr.status+')'},403);
      const data=await rr.json();
      if(rr.ok&&data.repositories?.some(x=>String(x.id)===REPO_ID)){permitted=true;break}
    }
    if(!permitted)return response(request,{error:'Install the GitHub App on wtbrissy/wtbrissy.github.io first'},403);
    return response(request,{access_token:t.access_token,expires_in:typeof t.expires_in==='number'?t.expires_in:null});
  }catch(e){const type=e?.name==='SyntaxError'?'invalid upstream JSON':e?.name==='TypeError'?'network or request error':'unexpected exception';console.warn('OAuth failure stage:',stage,'type:',type);return response(request,{error:'OAuth failed at '+stage+' ('+type+'). Please sign in again.'},502)}
}};