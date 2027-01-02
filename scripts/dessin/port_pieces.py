"""Les pièces validées du château et de la cathédrale des montagnes, aux couleurs du port : le même dessin, une autre palette (comme `trone.module`).
T : `trone.py`, Q : `cathedrale.py`, tous deux au port. python3 port_pieces.py <png> : la planche."""
import sys; sys.dont_write_bytecode = True
import os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
def _charge(nom, **de):
    f = os.path.join(ICI, nom+'.py'); m = type(sys)(nom+'_port'); m.__file__ = f; s = open(f, encoding='utf8').read().replace("'montagnes'", "'port'").replace("'roi_m'", "'roi_p'")
    for a, b in de.items(): s = s.replace(a.replace('_ESP_', ' '), b)
    return m, compile(s, f, 'exec')
T, _c = _charge('trone'); exec(_c, T.__dict__)
Q, _c = _charge('cathedrale'); _v = sys.modules.get('trone'); sys.modules['trone'] = T; exec(_c, Q.__dict__)
if _v: sys.modules['trone'] = _v
else: del sys.modules['trone']
def charge(nom, pays):
    """une pièce des plaines (`dortoir3`, ses murs et ses toits), au port"""
    import galion as G; m = type(sys)(nom+'_port'); m.__file__ = os.path.join(ICI, nom+'.py'); vieux = sys.modules.get('tresor'); sys.modules['tresor'] = G.TR
    try: exec(compile(open(m.__file__, encoding='utf8').read().replace("'plaines'", "'port'"), nom, 'exec'), m.__dict__)
    finally: sys.modules.pop('tresor'); vieux and sys.modules.__setitem__('tresor', vieux)
    return m
if __name__ == '__main__':
    from PIL import Image
    R = [T.rend(Q.nef(), 300, 600), T.rend(Q.clocher(0), 200, 620), T.rend(T.donjon(), 240, 620, peint=[T.peint_donjon]), T.rend(T.ronde_(30, 274, 62), 160, 480, peint=[T.etages(30, 274)]), T.rend(T.logis(70, 150), 240, 420), T.rend(T.porte(), 320, 520), T.rend(Q.chambre()[0], 1000, 520)]
    R = [r[0].crop(r[0].getbbox()) for r in R]+[Image.fromarray(T.balcon_())]; W = sum(r.width+16 for r in R); H = max(r.height for r in R)
    I = Image.new('RGBA', (W, H+20), (35, 110, 140, 255)); x = 8
    for r in R: I.alpha_composite(r, (x, H+10-r.height)); x += r.width+16
    I.convert('RGB').save(sys.argv[1])
