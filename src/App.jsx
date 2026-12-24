import {useEffect,useMemo,useRef,useState} from 'react';
import {Activity,ArrowUpRight,Github,GitFork,Globe2,HardDrive,RefreshCw,Volume2,VolumeX,Keyboard} from 'lucide-react';
const USER='Dhanesh45';
function Matrix({on}) {
 const ref=useRef(null);
 useEffect(()=>{const c=ref.current,ctx=c.getContext('2d');let raf,cols=[];
 const resize=()=>{c.width=innerWidth;c.height=innerHeight;cols=Array(Math.ceil(innerWidth/17)).fill(0).map(()=>Math.random()*-40)};
 resize();addEventListener('resize',resize);
 if(!on){ctx.clearRect(0,0,c.width,c.height);return()=>removeEventListener('resize',resize)}
 const draw=()=>{ctx.fillStyle='rgba(3,9,6,.10)';ctx.fillRect(0,0,c.width,c.height);ctx.font='12px monospace';
 cols.forEach((y,i)=>{ctx.fillStyle=Math.random()>.96?'#caffdf':'rgba(0,255,102,.48)';ctx.fillText('アカサタナ0123456789'[Math.random()*15|0],i*17,y*17);cols[i]=y*17>innerHeight&&Math.random()>.975?0:y+.5});raf=requestAnimationFrame(draw)};
 raf=requestAnimationFrame(draw);return()=>{cancelAnimationFrame(raf);removeEventListener('resize',resize)};
 },[on]);return <canvas ref={ref} className={'matrix '+(on?'on':'')}/>;
}
function Boot({done}) {
 const lines=['INITIALIZING DHANESH.EXE KERNEL...','LOADING PROFILE INTERFACE ........ OK','CONNECTING TO GITHUB API .......... OK','STARTING MATRIX DISPLAY .......... OK','ALL SYSTEMS OPERATIONAL.'];
 const [n,setN]=useState(0);
 useEffect(()=>{let t=setInterval(()=>setN(v=>{if(v>=lines.length){clearInterval(t);setTimeout(done,500);return v}return v+1}),300);return()=>clearInterval(t)},[]);
 return <div className="boot"><div className="bootbox"><div className="dots">● <i>●</i> <b>●</b><span> DHANESH.EXE // BOOT</span></div><h1>D<span>_</span></h1><small>CYBERNETIC PROFILE SYSTEM · BUILD 2026</small>{lines.slice(0,n).map((x,i)=><p key={x}><em>[{String(i+1).padStart(2,'0')}]</em> {x}</p>)}<div className="progress"><i style={{width:(n/lines.length*100)+'%'}}/></div><button onClick={done}>SKIP BOOT ↗</button></div></div>
}
function Terminal({user,repos,stars,sound}) {
 const [history,setHistory]=useState(['DHANESH.EXE interactive shell [version 1.0]','Type "help" to see available commands.']);
 const [value,setValue]=useState('');const input=useRef();
 const run=e=>{e.preventDefault();let cmd=value.trim().toLowerCase();if(!cmd)return;
 const map={help:['help · whoami · github · repos · stack · contact · date · clear'],whoami:['Dhanesh Prabhu (@Dhanesh45)','Aspiring full-stack developer · problem solver · anime enthusiast'],github:[`Public repositories: ${user?.public_repos??'loading'}`,`Followers: ${user?.followers??'loading'}`,`Total repository stars: ${stars}`],repos:repos.slice(0,8).map(r=>`${r.name}  ★ ${r.stargazers_count}  ${r.language||'Code'}`),stack:['JavaScript · React · Node.js · Java · HTML · CSS · MySQL · Git'],contact:['GitHub: https://github.com/Dhanesh45'],date:[new Date().toString()]};
 setHistory(h=>cmd==='clear'?[]:[...h,`root@dhanesh:~$ ${cmd}`,...(map[cmd]||['command not found: '+cmd,'Type "help" for available commands.'])].slice(-22));setValue('');
 if(sound){try{let c=new(window.AudioContext||window.webkitAudioContext)(),o=c.createOscillator(),g=c.createGain();o.frequency.value=620;g.gain.value=.025;o.connect(g);g.connect(c.destination);o.start();o.stop(c.currentTime+.05)}catch{}}
 };
 return <section className="terminal panel"><div className="window"><span/> <span/> <span/> <b>dhanesh45@github: ~/profile — zsh</b><small>tmux 3.4</small></div>
 <div className="termgrid"><div className="identity"><small>[pane 0: identity]</small><div className="avatarframe">{user?.avatar_url?<img src={user.avatar_url}/>:<b>D_</b>}</div><p className="green">$ whoami</p><strong>Dhanesh45 ({user?.name||'Dhanesh Prabhu'})</strong></div>
 <div className="neofetch"><small>[pane 1: neofetch --github]</small><p className="green">dhanesh45@github.com</p>{[['user',`${user?.name||'Dhanesh Prabhu'} (@dhanesh45)`],['bio',user?.bio||'Developer · Problem solver'],['stack','JavaScript · React · Java · CSS'],['repos',`${user?.public_repos??'—'} public · ★ ${stars} stars`],['social',`${user?.followers??'—'} followers · GitHub`],['web','github.com/dhanesh45']].map(([k,v])=><div className="info" key={k}><b>{k}</b><span>: {v}</span></div>)}<div className="swatches">{['#263c32','#f36b72','#30d99c','#e7c448','#6398f5','#df75b8','#37c4e4','#e0e9e4'].map(c=><i style={{background:c}} key={c}/>)}</div></div></div>
 <div className="history">{history.map((x,i)=><p key={i}>{x}</p>)}</div><form onSubmit={run} className="command"><label>root@dhanesh:~$</label><input ref={input} value={value} onChange={e=>setValue(e.target.value)} placeholder="type help..." autoComplete="off"/><button><Keyboard size={15}/></button></form><div className="status"><b>NORMAL</b><span>0:profile* 1:repos 2:widgets</span><span>UTF-8 | LIVE | 100%</span></div></section>
}
function App(){
 const [user,setUser]=useState(null),[repos,setRepos]=useState([]),[loading,setLoading]=useState(true),[error,setError]=useState('');
 const [boot,setBoot]=useState(true),[matrix,setMatrix]=useState(true),[sound,setSound]=useState(false),[playing,setPlaying]=useState(true),[score,setScore]=useState(112);
 const load=async()=>{setLoading(true);setError('');try{let [u,r]=await Promise.all([fetch(`https://api.github.com/users/${USER}`),fetch(`https://api.github.com/users/${USER}/repos?per_page=100&sort=updated`)]);if(!u.ok||!r.ok)throw Error('GitHub API unavailable or rate limited. Retry shortly.');setUser(await u.json());let data=await r.json();setRepos(data.filter(x=>!x.fork).sort((a,b)=>b.stargazers_count-a.stargazers_count))}catch(e){setError(e.message)}finally{setLoading(false)}};
 useEffect(()=>{load()},[]);useEffect(()=>{if(!playing)return;let t=setInterval(()=>setScore(s=>s+(Math.random()>.7?1:0)),1800);return()=>clearInterval(t)},[playing]);
 const stars=useMemo(()=>repos.reduce((a,r)=>a+(r.stargazers_count||0),0),[repos]);
 const cells=useMemo(()=>Array.from({length:182},(_,i)=>((i*13+Math.floor(i/7)*7)%17>13?4:(i*13)%17>10?3:(i*13)%17>7?2:(i*13)%17>4?1:0)),[]);
 return <main><Matrix on={matrix}/><div className="scanlines"/>{boot&&<Boot done={()=>setBoot(false)}/>}
 <header className="topbar"><b><i>D</i> DHANESH.EXE <small>PERSONAL DEVELOPER SYSTEM</small></b><nav><a href="#overview">Overview</a><a href="#repositories">Repositories</a><a href="https://github.com/Dhanesh45" target="_blank">GitHub ↗</a></nav></header>
 <div className="layout" id="overview"><aside><section className="profile panel"><div className="avatar">{user?.avatar_url?<img src={user.avatar_url}/>:<b>D_</b>}</div><h1>{user?.login||USER.toLowerCase()}</h1><p className="muted">{user?.name||'Dhanesh Prabhu'} · developer</p><p className="bio">{user?.bio||'Building ideas into reality, one commit at a time.'}</p><div className="stats">{[[user?.public_repos,'PUBLIC REPOS',HardDrive],[stars,'TOTAL STARS',Activity],[user?.followers,'FOLLOWERS',Globe2],[user?.following,'FOLLOWING',GitFork]].map(([v,l,I])=><div key={l}><I/><b>{v??'—'}</b><small>{l}</small></div>)}</div><a className="sideLink" href="https://github.com/Dhanesh45">⌘ GitHub profile ↗</a><a className="sideLink" href="https://github.com/Dhanesh45?tab=repositories">▣ All repositories ↗</a><p className="online">● PROFILE SYSTEM ONLINE</p></section>
 <section className="panel controls"><button onClick={()=>setMatrix(x=>!x)}>✳ Matrix rain <b>{matrix?'ON':'OFF'}</b></button><button onClick={()=>setSound(x=>!x)}>{sound?<Volume2/>:<VolumeX/>} Sound effects <b>{sound?'ON':'OFF'}</b></button><button onClick={load}><RefreshCw/> Refresh GitHub data</button></section></aside>
 <div className="maincol"><Terminal user={user} repos={repos} stars={stars} sound={sound}/>
 <section className="panel"><div className="sectionhead"><b>[02]　 CONTRIBUTION ACTIVITY</b><small>@dhanesh45</small></div><div className="game"><div className="gamebar"><span>● ● ●</span><b>[ space shooter ]</b><small>@dhanesh45 · LIVE SVG</small></div><div className="heatwrap"><div className="days">MON<br/><br/>WED<br/><br/>FRI</div><div className="heat">{cells.map((v,i)=><i className={'l'+v} key={i}/>)}</div><div className={'ship '+(playing?'moving':'')}>▲</div></div><div className="gamefoot"><span>■ CONTRIBUTION GRID · DEMO VISUAL</span><b>SCORE {score}</b><button onClick={()=>setPlaying(x=>!x)}>{playing?'PAUSE':'PLAY'}</button></div></div><p className="note">The animated heatmap is a visual demo, not live contribution history. We can connect verified contribution data in a later step.</p></section>
 <section className="panel" id="repositories"><div className="sectionhead"><b>[01]　 SELECTED REPOSITORIES</b><small>{repos.length} PUBLIC REPOS</small></div>{loading&&<p className="loading">CONNECTING TO GITHUB API...</p>}{error&&<p className="error">{error}</p>}<div className="repos">{repos.slice(0,6).map((r,i)=><a className="repo" href={r.html_url} target="_blank" key={r.id}><b><em>[{String(i+1).padStart(2,'0')}]</em> {r.name} ↗</b><p>{r.description||'No description added yet.'}</p><small>● {r.language||'CODE'}　 ★ {r.stargazers_count}　⑂ {r.forks_count}</small></a>)}</div><a className="all" href="https://github.com/Dhanesh45?tab=repositories">ACCESS ALL REPOSITORIES ↗</a></section>
 <div className="bottom"><section className="panel"><div className="sectionhead"><b>[03] TECH ARSENAL</b></div><div className="tags">{['JavaScript','React','Node.js','Java','HTML5','CSS3','MySQL','Git'].map(x=><i key={x}>{x}</i>)}</div></section><section className="panel"><div className="sectionhead"><b>[04] NETWORK</b></div><a className="network" href="https://github.com/Dhanesh45">GitHub · github.com/Dhanesh45 ↗</a></section></div>
 <footer>DHANESH.EXE // END OF TRANSMISSION <span>REACT · VITE · GITHUB API</span></footer></div></div></main>
}
export default App;
