"""Le prologue en diapositives : un seul fichier, à ouvrir dans un navigateur. python3 prologue/diapo.py -> prologue.html
Chaque planche se joue (planche*.mp4), puis tourne en boucle jusqu'à la touche suivante."""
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
#t{display:none}@media(pointer:coarse){#c{display:none}#t{display:inline}}@media(pointer:coarse) and (orientation:portrait){#t::after{content:' Tourne le téléphone pour voir en grand.'}}#a{right:70px}
</style></head><body><div id="s"><video id="i" muted playsinline></video><video id="b" muted playsinline loop></video></div><div id="a"><span id="c">→, espace ou clic : suivante &nbsp; ← : précédente &nbsp; F : plein écran</span><span id="t">Touche l'écran : suivante. À gauche : précédente.</span></div><div id="p"></div><script>
const V=__V__,$=x=>document.getElementById(x),s=$('s'),i=$('i'),b=$('b');let n=0,libre=true;
function url(d){const t=atob(d),u=new Uint8Array(t.length);for(let k=0;k<t.length;k++)u[k]=t.charCodeAt(k);return URL.createObjectURL(new Blob([u],{type:'video/mp4'}))}
const U=V.map(v=>v.map(url));
function joue(){i.src=U[n][0];b.src=U[n][1];b.load();b.classList.remove('v');i.classList.add('v');i.play().catch(()=>{});if(U[n+1])fetch(U[n+1][0]).catch(()=>{});$('p').textContent=(n+1)+' / '+V.length}
i.onended=()=>{b.play().catch(()=>{});b.classList.add('v')};
function va(d){const m=n+d;if(!libre||m<0||m>=V.length)return;libre=false;s.style.opacity=0;$('a').style.opacity=0;setTimeout(()=>{n=m;joue();s.style.opacity=1;libre=true},260)}
function plein(){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen&&document.documentElement.requestFullscreen().catch(()=>{})}
addEventListener('keydown',e=>{if(e.repeat||e.ctrlKey||e.metaKey||e.altKey)return;const k=e.key;if(['ArrowRight','ArrowDown',' ','Enter','PageDown'].includes(k)){e.preventDefault();va(1)}else if(['ArrowLeft','ArrowUp','Backspace','PageUp'].includes(k)){e.preventDefault();va(-1)}else if(k=='f'||k=='F')plein()});
addEventListener('click',e=>va(e.clientX<innerWidth*.25?-1:1));joue();
</script></body></html>"""
if __name__ == '__main__':
    with multiprocessing.Pool() as p: R = p.map(planche, range(1, 16), 1)
    for n, k, saut, a, b in R: print(n, k, round(saut, 1), len(a) // 1024, len(b) // 1024)
    if len(sys.argv) > 1:                # python3 prologue/diapo.py DOSSIER : une page légère, ses vidéos à côté (pour un lien)
        ou = sys.argv[1]; os.makedirs(ou, exist_ok=True)
        for n, k, _, a, b in R:
            for q, x in (('a', a), ('b', b)): open(f'{ou}/{n}{q}.mp4', 'wb').write(base64.b64decode(x))
        L = PAGE.replace('__V__', '[' + ','.join(f'["{n}a.mp4","{n}b.mp4"]' for n in range(1, 16)) + ']').replace('const U=V.map(v=>v.map(url));', 'const U=V;').replace('</title>', '</title><meta name="claude:search" content="Un prologue animé en pixel art, en quinze planches avec leur texte : une île, trois familles nobles, un Empire et une poule en or. On passe les planches avec les flèches, la barre espace ou en touchant l\'écran. Plein écran, fond noir. Diaporama, cinématique, storyboard, intro de jeu vidéo.">')
        i = L.index('function url('); L = L[:i] + L[L.index('const U=V'):]; open(ou + '/index.html', 'w').write(L); sys.exit()
    open(os.path.join(ICI, 'prologue.html'), 'w').write(PAGE.replace('__V__', '[' + ','.join(f'["{a}","{b}"]' for *_, a, b in R) + ']'))
