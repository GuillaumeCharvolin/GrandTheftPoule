"""Le prologue en diapositives, pour un navigateur : python3 prologue/diapo.py DOSSIER -> index.html et ses vidéos. Avant : prologue/son/mixe.py MUSIQUE DOSSIER, qui y met le son (fil.mp3, f*.mp3, v*.mp3).
Chaque planche se joue (planche*.mp4), puis tourne en boucle jusqu'à la touche suivante ; la musique est un seul morceau : si on s'attarde, elle tourne sur les mesures de la planche, et passe à la suite en mesure, sans coupure."""
import base64, importlib, multiprocessing, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
W, H, N, FIN = 480, 270, 48, 15        # FIN : les images où le noir revient, à la fin d'un film
FINAL = {7: (1.3,), 15: (1.,)}           # l'état où ces planches s'arrêtent : les trésors fondus, le titre
def video(images):
    with tempfile.TemporaryDirectory() as d:
        ou = d + '/v.mp4'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12.5', '-i', '-', '-vf', 'scale=960:540:flags=neighbor:out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-threads', '1', ou], input=images.tobytes(), check=True); return base64.b64encode(open(ou, 'rb').read()).decode()
def planche(n):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ICI}/planche{n}.mp4', '-vf', f'fps=12.5,scale={W}:{H}:flags=neighbor', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    A = np.frombuffer(b, np.uint8).reshape(-1, H, W, 3); E = len(A) - FIN; m = importlib.import_module(f'planche{n}'); import planche4 as P
    B = np.stack([np.array(P.ecrire(m.image((E + i) % N, *FINAL.get(n, ())), 999, m.TEXTE)) for i in range(N)]); saut = float(np.abs(A[E - 1].astype(int) - B[-1]).mean())
    return n, len(A), saut, video(A[:E]), video(B)
PAGE = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Le prologue</title><style>
html,body{margin:0;height:100%;background:#05060e;overflow:hidden;cursor:pointer;-webkit-user-select:none;user-select:none;touch-action:manipulation}
#s{position:fixed;inset:0;transition:opacity .25s}video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;image-rendering:pixelated;visibility:hidden}video.v{visibility:visible}
#a,#p{position:fixed;bottom:max(12px,env(safe-area-inset-bottom));color:#e6dcc0;font:14px system-ui,sans-serif;opacity:.55;pointer-events:none;transition:opacity .6s}#a{left:16px}#p{right:16px}
#d{position:fixed;inset:0;display:flex;flex-direction:column;gap:14px;align-items:center;justify-content:center;background:#05060e;color:#e6dcc0;font:22px Georgia,serif;text-align:center;transition:opacity .5s}#d small{font:14px system-ui,sans-serif;opacity:.6}
#t{display:none}@media(pointer:coarse){#c{display:none}#t{display:inline}}@media(pointer:coarse) and (orientation:portrait){#t::after{content:' Tourne le téléphone pour voir en grand.'}}#a{right:70px}
</style></head><body><div id="s"><video id="i" muted playsinline></video><video id="b" muted playsinline loop></video></div><div id="a"><span id="c">→, espace ou clic : suivante &nbsp; ← : précédente &nbsp; F : plein écran &nbsp; M : son</span><span id="t">Touche l'écran : suivante. À gauche : précédente.</span></div><div id="p"></div><div id="d">Clique ou appuie sur une touche pour commencer<small>Avec le son</small></div><script>
const V=__V__,VOIX=__X__,BOUCLE=__M__,MES=__B__,FIL='__F__',$=x=>document.getElementById(x),s=$('s'),i=$('i'),b=$('b');let n=0,libre=true,parti=false,muet=false;
// la musique : un seul morceau ; deux lectures ne se croisent qu'au passage d'une planche, sur un temps
let ctx,gain,piste,lect=null;const TEMPS=MES/4;
function prepare(){ctx=new AudioContext();gain=ctx.createGain();gain.connect(ctx.destination);const d=atob(FIL),u=new Uint8Array(d.length);for(let k=0;k<d.length;k++)u[k]=d.charCodeAt(k);return ctx.decodeAudioData(u.buffer).then(x=>{piste=x;musique()})}
function ou(l,t){let p=l.pos+(t-l.t);if(p>=l.fin)p=l.deb+(p-l.deb)%(l.fin-l.deb);return p}                  // où en est une lecture
function musique(){if(!piste)return;const [e,d,f]=BOUCLE[n],cale=e%1!=0,x=ctx.currentTime;let t=x+.03;
if(lect&&!cale){const p=ou(lect,t),r=TEMPS*2;t+=(r-p%r)%r}                  // on attend la demi-mesure, sauf quand l'image commande (l'éveil, le titre)
const a=ctx.createBufferSource(),g=ctx.createGain(),l={a,g,t,pos:e*MES,deb:d*MES,fin:f*MES};a.buffer=piste;if(n<14){a.loop=true;a.loopStart=l.deb;a.loopEnd=l.fin}
a.connect(g);g.connect(gain);const q=lect?(cale?.5:.12):.02;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(1,t+q);a.start(t,l.pos);
if(lect){const o=lect,z=cale?.9:1.4;if(o.t>x){o.g.gain.cancelScheduledValues(0);o.g.gain.value=0;o.a.stop()}else{o.g.gain.cancelScheduledValues(t);o.g.gain.setValueAtTime(1,t);o.g.gain.linearRampToValueAtTime(0,t+z);o.a.stop(t+z+.1)}}lect=l}
// le reste : un fond, une voix ; chacun se fond dans le suivant
const P={};let duck=1;
function son(k,src,vol,loop){const o=P[k];if(o&&o.src0===src)return;if(o){o.but=0;o.meurt=true}const a=new Audio(src);a.loop=loop;a.preload='auto';const q={a,src0:src,but:vol,v:0,k};q.a.volume=0;a.muted=muet;a.play().catch(()=>{});P[k]=q;T.push(q)}
let T=[];setInterval(()=>{const v=P.v,parle=VOIX&&v&&!v.a.paused&&!v.a.ended&&V[n][2];duck+=((parle?.5:1)-duck)*.08;T=T.filter(q=>{q.v+=Math.sign(q.but-q.v)*Math.min(Math.abs(q.but-q.v),.045);q.a.volume=Math.max(0,Math.min(1,q.v));if(q.meurt&&q.v<=0){q.a.pause();q.a.removeAttribute('src');return false}return true});if(gain)gain.gain.value=muet?0:duck},50);
function sons(){musique();son('f','f'+(n+1)+'.mp3',1,true);if(P.v){P.v.but=0;P.v.meurt=true;P.v=null}son('v','v'+(n+1)+'.mp3',1,false);P.v.v=1}
function joue(){i.src=V[n][0];b.src=V[n][1];b.load();b.classList.remove('v');i.classList.add('v');i.play().catch(()=>{});sons();$('p').textContent=(n+1)+' / '+V.length}
i.onended=()=>{b.play().catch(()=>{});b.classList.add('v')};
function part(){if(parti)return false;parti=true;$('d').style.opacity=0;setTimeout(()=>$('d').remove(),500);prepare();joue();return true}
function va(d){if(part())return;const m=n+d;if(!libre||m<0||m>=V.length)return;libre=false;s.style.opacity=0;$('a').style.opacity=0;setTimeout(()=>{n=m;joue();s.style.opacity=1;libre=true},260)}
function plein(){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen&&document.documentElement.requestFullscreen().catch(()=>{})}
addEventListener('keydown',e=>{if(e.repeat||e.ctrlKey||e.metaKey||e.altKey)return;const k=e.key;if(['ArrowRight','ArrowDown',' ','Enter','PageDown'].includes(k)){e.preventDefault();va(1)}else if(['ArrowLeft','ArrowUp','Backspace','PageUp'].includes(k)){e.preventDefault();va(-1)}else if(k=='f'||k=='F')plein();else if(k=='m'||k=='M'){muet=!muet;T.forEach(q=>q.a.muted=muet)}else if(k.length==1)part()});
addEventListener('click',e=>va(e.clientX<innerWidth*.25?-1:1));
</script></body></html>"""
if __name__ == '__main__':
    with multiprocessing.Pool() as p: R = p.map(planche, range(1, 16), 1)
    for n, k, saut, a, b in R: print(n, k, round(saut, 1), len(a) // 1024, len(b) // 1024)
    import json; sys.path.insert(0, ICI + '/son'); import mixe; ou = sys.argv[1]; os.makedirs(ou, exist_ok=True)
    for n, k, _, a, b in R:
        for q, x in (('a', a), ('b', b)): open(f'{ou}/{n}{q}.mp4', 'wb').write(base64.b64decode(x))
    L = PAGE.replace('__V__', json.dumps([[f'{n}a.mp4', f'{n}b.mp4', n < 15] for n in range(1, 16)]).replace('"true"', 'true')).replace('__M__', json.dumps([mixe.BOUCLE[n] for n in range(1, 16)])).replace('__B__', str(mixe.MESURE)).replace('__X__', str(int(os.path.exists(ICI + '/son/voix/1.ogg')))).replace('__F__', base64.b64encode(open(ou + '/fil.mp3', 'rb').read()).decode()).replace('</title>', '</title><meta name="claude:search" content="Un prologue animé en pixel art, en quinze planches, avec musique et bruits : une île, trois familles nobles, un Empire et une poule en or. On passe les planches avec les flèches, la barre espace ou en touchant l\'écran. Plein écran, fond noir. Diaporama, cinématique, storyboard, intro de jeu vidéo.">')
    open(ou + '/index.html', 'w').write(L)
