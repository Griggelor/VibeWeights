"""dev83 new frozen cases. Never used in adaptation."""
from probe_three_domain_population import GOALS
PHRASES=[
 ('the appreciative or critical tone of the opening passage','whether the middle utterance seeks an answer','whether the last assertion is consistent with the spatial premise'),
 ('positive or negative judgment in the first text','whether the second text requests information','whether the final spatial inference is justified'),
 ('the favorability of the initial description','question versus assertion in the next sentence','logical consistency of the final pair of spatial descriptions'),
 ('whether the opening account expresses satisfaction','whether the intermediate sentence asks something','whether the closing spatial claim follows from its premise')]
INSTRUCTIONS=[['Determine '+ ' together with '.join(row[i] for i in g)+'.' for row in PHRASES] for g in GOALS]
TEXTS=[
 [('The marquetry on the bureau was beautifully executed.',1),('The marquetry on the bureau was appallingly sloppy.',0),
 ('The ferry excursion was a delightful experience.',1),('The ferry excursion was a miserable experience.',0),
 ('The restored fresco looks absolutely splendid.',1),('The restored fresco looks disappointingly ugly.',0),
 ('The new reading lamp is exceptionally practical.',1),('The new reading lamp is maddeningly impractical.',0),
 ('The ceramic mosaic is a masterpiece of craftsmanship.',1),('The ceramic mosaic is a disgraceful piece of work.',0),
 ('The alpine retreat was pleasantly relaxing.',1),('The alpine retreat was deeply unpleasant.',0),
 ('The seamstress made a superb velvet cloak.',1),('The seamstress made a dreadful velvet cloak.',0),
 ('The pastry chef created a delicious tart.',1),('The pastry chef created a revolting tart.',0)],
 [('When will the astronomer adjust the telescope?',1),('The astronomer will adjust the telescope after dusk.',0),
 ('Who moved the oak music stand?',1),('The apprentice moved the oak music stand.',0),
 ('Could we use the spare rowing boat?',1),('We used the spare rowing boat.',0),
 ('Which drawer holds the copper thimbles?',1),('The upper drawer holds the copper thimbles.',0),
 ('Has the gardener pruned the climbing roses?',1),('The gardener has pruned the climbing roses.',0),
 ('Where did the courier leave the parcel?',1),('The courier left the parcel on the porch.',0),
 ('Will the watchmaker replace the tiny spring?',1),('The watchmaker will replace the tiny spring.',0),
 ('Did the geologist collect the basalt samples?',1),('The geologist collected the basalt samples.',0)],
 [(f'{p} {q}',y) for p,a,b in [
 ('The ochre cushion is above the walnut box.','The walnut box is below the ochre cushion.','The walnut box is above the ochre cushion.'),
 ('The pewter spoon is left of the linen napkin.','The linen napkin is right of the pewter spoon.','The linen napkin is left of the pewter spoon.'),
 ('The turquoise scarf is below the mahogany frame.','The mahogany frame is above the turquoise scarf.','The mahogany frame is below the turquoise scarf.'),
 ('The amber bead is right of the porcelain cup.','The porcelain cup is left of the amber bead.','The porcelain cup is right of the amber bead.'),
 ('The mossy stone is above the leather satchel.','The leather satchel is below the mossy stone.','The leather satchel is above the mossy stone.'),
 ('The cream plate is left of the velvet pouch.','The velvet pouch is right of the cream plate.','The velvet pouch is left of the cream plate.'),
 ('The bronze buckle is below the silk ribbon.','The silk ribbon is above the bronze buckle.','The silk ribbon is below the bronze buckle.'),
 ('The jade figurine is right of the clay pitcher.','The clay pitcher is left of the jade figurine.','The clay pitcher is right of the jade figurine.')] for q,y in ((a,1),(b,0))]]
