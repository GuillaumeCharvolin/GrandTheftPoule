"""Des essais de conteur (1/1/2027 : la première voix de synthèse, « très mauvaise », est retirée). python3 prologue/son/voix.py MODELE SORTIE [A B C D] -> SORTIE/essai_A.wav…
MODELE : le dossier de Qwen3-TTS-12Hz-1.7B-VoiceDesign (huggingface.co, licence Apache 2.0) ; il faut le paquet Python qwen-tts. Environ dix secondes de calcul par seconde de voix, sans carte graphique.
mixe.py prend la voix dans prologue/son/voix/N.ogg (1 à 14, une par planche), qu'elle vienne d'ici ou d'un vrai micro ; sans ces fichiers, le film est sans voix."""
import sys
CONTEURS = {'A': "Un vieux conteur français, voix grave, chaude et un peu rauque, accent de France parfaitement natif. Il raconte une légende au coin du feu, lentement, avec retenue, de vraies pauses entre les phrases et un sourire discret dans la voix.",
    'B': "Une conteuse française d'une cinquantaine d'années, voix basse, posée et mystérieuse, accent de France natif. Elle raconte une légende ancienne, lentement, avec de longs silences et beaucoup de calme.",
    'C': "Un narrateur français de cinéma, homme d'âge mûr, voix très grave, ample et profonde, accent de France natif. Ton de légende : solennel, lent, presque murmuré par endroits, avec de vraies pauses.",
    'D': "Un homme français d'une quarantaine d'années, voix chaude, naturelle, proche du micro, accent de France natif. Il raconte simplement, comme à un ami, avec calme et une pointe d'ironie."}
TEXTE = "La deuxième donna une coupe d'or. Une ancêtre l'avait gagnée à la course, contre les plus beaux chevaux du pays. Elle montait un âne."
if __name__ == '__main__':
    import soundfile, torch; from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map='cpu', dtype=torch.bfloat16)
    for k in sys.argv[3:] or CONTEURS:
        torch.manual_seed(7); w, sr = m.generate_voice_design(text=TEXTE, instruct=CONTEURS[k], language='French'); soundfile.write(f'{sys.argv[2]}/essai_{k}.wav', w[0], sr)
