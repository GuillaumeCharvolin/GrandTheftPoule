"""Les planches faites, à la suite, comme au lancement du jeu. python3 prologue/suite.py -> suite.gif, suite.mp4"""
import itertools, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import planche4, planche5, planche6, planche7
if __name__ == '__main__': planche4.encode(os.path.join(planche4.ICI, 'suite'), itertools.chain(planche4.film(), planche5.film(), planche6.film(), planche7.film()))
