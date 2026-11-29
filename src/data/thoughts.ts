// « Ce qui me trotte dans la tête » : une phrase par personnage, dans son panneau de discussion.
// C'est là que le joueur découvre les mécaniques du monde (voir docs/audit-indices.md et docs/panneaux-discussion.md).
// Ordre de recherche : par personnage, puis par charge, puis par métier.
// Jetons remplacés à l'affichage : {recrue} (le paysan que le capitaine recruterait), {si-tombe} / {Si-tombe}
// (« si l'un de nous tombait », « si deux d'entre nous tombaient »… selon les gardes en surplus), {heritiere}, {roi}, {capitaine}.

export const THOUGHTS_BY_ID: Record<string, string> = {
  aldric: 'Ma garde m\'est fidèle tant que je la paie, chaque matin, avec le trésor qui est là, devant mon trône. Il se remplit de l\'impôt des paysans, au jour 1. La fête du jour 5 coûte cher, aussi.',
  isaure: 'Père règne. Il n\'a jamais manqué une audience : il reste dans la grande salle du matin au soir, et le soir nous veillons avec lui… sauf le soir de la fête. Un jour, ce sera moi : je suis sa fille… si la cour le veut bien.',
  ermengarde: 'Je collecte l\'impôt au jour 1 et je le dépose au trésor, dans la grande salle, devant le trône, avant 13 h. Sans lui, le roi ne paierait plus ses gardes.',
  baudouin: 'Si le roi mourait, c\'est nous, les nobles, qui choisirions son successeur, le lendemain à 9 h. {heritiere} a le sang royal… mais une voix se gagne, par des cadeaux et des services. Un étranger ? Il faudrait d\'abord qu\'un noble le présente à la cour. Et si le roi était assassiné sans qu\'on prenne le coupable, la cour voterait entre nobles.',
  hugo: 'La garde suit le roi tant qu\'il la paie et qu\'elle le respecte. Un roi dont on raconte des crimes, on ne l\'arrête pas, bien sûr… mais mes hommes ne le respecteraient plus. Si un jour mes hommes respectaient quelqu\'un d\'autre davantage… Et {si-tombe}, je prendrais {recrue} dans la garde : c\'est le paysan que j\'apprécie le plus.',
  gautier: 'On manque toujours de bras à la garde. {Si-tombe}, le capitaine prendrait {recrue} : c\'est le paysan qu\'il apprécie le plus.',
  roland: 'Je me méfie des étrangers, comme tous les gardes. Mais je respecte ceux qui aident le village. Et un petit larcin, je ne le vois pas toujours… chez quelqu\'un que j\'aime bien.',
  thibaut: 'La nuit, on ne voit pas à trois pas. Et personne n\'a d\'yeux dans le dos : c\'est par derrière qu\'on se fait surprendre.',
  colin: 'Le capitaine fait passer les ordres à la relève, à 7 h et 19 h. Un avis de recherche met du temps à faire le tour de la garde.',
  josse: 'L\'impôt est lourd, et le roi s\'en sert pour payer ses gardes chaque matin. Si un jour son trésor était vide, plus de gardes pour le protéger… et si quelqu\'un en qui on croit nous appelait à nous soulever, le peuple choisirait son roi.',
  guillemette: 'J\'ai le sommeil léger : le moindre bruit me réveille. Et si Josse n\'est pas rentré à 23 h, je m\'inquiète. Chez nous, on salue toujours celui qui nous offre du pain : on se tourne vers lui et on s\'arrête pour le manger.',
  raoul: 'Josse et moi, c\'est la guerre depuis toujours. Lui, je ne le défendrai jamais.',
  berthe: 'Mon mari dit qu\'à la mort du roi, la cour voterait. Qu\'un étranger n\'y a sa chance que si un noble le présente à la cour… et qu\'on a jugé le coupable, si le roi a été tué.',
  arnaud: 'Le soir, à 22 h, je range tout dans mon coffre. Comme tout le monde : ce qu\'on a dans les poches, on ne le garde pas.',
  enguerrand: 'Gautier, à la garde, c\'est mon ami. On se serre les coudes : personne ne croit du mal de ceux qu\'il aime. Et mon grand-père disait qu\'un vieux coffre dort quelque part derrière le château, tout au nord-est… je ne l\'ai jamais trouvé.',
  aude: 'À la taverne, on entend tout. Une nouvelle passe de bouche en bouche… et s\'use un peu à chaque fois.',
  fulbert: 'La rivière est traîtresse : qui y tombe n\'en ressort pas, et ce qu\'on y perd, on ne le retrouve jamais.',
  mahaut: 'Avant, je faisais des remèdes. Maintenant je travaille aux champs, comme les autres : le pain est le meilleur des remèdes, il remet un homme d\'aplomb.',
  perrin: 'Je coupe du bois avec mon père. Le jour de la fête, tout le village est à la taverne ou sur la place… sauf le roi, qui reste dans sa grande salle.',
  gervais: 'Le soir, tout le village passe ici. Si tu veux qu\'une nouvelle circule, c\'est l\'endroit : une rumeur bien placée fait plus de mal que mille médisances, chacun la répète et la croit. Mais gare : un menteur démasqué au procès, on remonte jusqu\'à lui. Et ma bière est traîtresse : une chope, et un homme s\'endort sur la table (les femmes n\'y touchent pas).',
  ysengrin: 'Je rachète tout, au jour du marché, sans poser de questions. Et je vends de bonnes lames : une dague, ça se cache mieux qu\'une épée.',
};

/** Pour une charge (si le personnage n'a pas de phrase à lui : un nouveau roi, un nouveau capitaine…). */
export const THOUGHTS_BY_CHARGE: Record<string, string> = {
  roi: 'Ma garde m\'est fidèle tant que je la paie, chaque matin, avec le trésor de la grande salle. Le trésor se remplit de l\'impôt des paysans.',
  capitaine: 'La garde suit le roi tant qu\'il la paie et qu\'elle le respecte. {Si-tombe}, je prendrais {recrue} dans la garde : c\'est le paysan que j\'apprécie le plus.',
  tavernier: 'Je tiens la taverne. Le soir, tout le village passe ici, et je remarque vite qui manque.',
  collecteur: 'Je collecte l\'impôt au jour 1 : avec, le roi paie ses gardes chaque matin.',
};

/** Pour un métier (les nouveaux venus, ceux qui ont changé de métier). */
export const THOUGHTS_BY_CLASS: Record<string, string> = {
  courtisan: 'Si le roi mourait, la cour voterait pour son successeur. Une voix se gagne.',
  garde: 'Un coup de dague dans le dos, et c\'est fini. Assommer, c\'est une bagarre ; achever quelqu\'un à terre, c\'est un meurtre.',
  fermier: 'L\'impôt est lourd. Sans lui, le roi ne paierait plus ses gardes.',
  bucheron: 'Le soir, je range tout dans mon coffre.',
  saunier: 'La rivière est traîtresse.',
  marchand: 'Je rachète tout, sans poser de questions.',
  'sans-metier': 'Je ne suis pas d\'ici.',
};

/** Si le capitaine n'a personne à recruter. */
export const NO_RECRUIT = 'personne (il n\'y a plus de paysan à recruter)';
