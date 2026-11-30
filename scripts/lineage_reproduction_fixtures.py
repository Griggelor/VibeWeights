"""dev86 fresh holdout, never used for learning or admission."""
from probe_three_domain_population import GOALS
PHRASES=[
 ("the favorable or unfavorable opinion in the opening text","whether the middle text seeks information","whether the last spatial inference is supported"),
 ("the positive or negative appraisal of the initial account","whether the following utterance asks a question","whether the concluding spatial assertion follows"),
 ("the attitude conveyed by the first passage","inquiry versus declaration in the second passage","the logical validity of the inverse spatial claim"),
 ("the approval or disapproval expressed in the opening excerpt","whether an answer is requested in the next excerpt","whether the last spatial pair is consistent")]
INSTRUCTIONS=[["Identify "+" as well as ".join(row[i] for i in g)+"." for row in PHRASES] for g in GOALS]
TEXTS=[
 [(f"The {subject} was {quality}.",label) for subject,pos,neg in [
 ("glassblower's ornament","remarkably beautiful","remarkably ugly"),
 ("guided cave tour","thoroughly enjoyable","thoroughly unpleasant"),
 ("new violin case","exceptionally useful","exceptionally useless"),
 ("restored sundial","a superb achievement","a dreadful mess"),
 ("pear crumble","absolutely delicious","absolutely revolting"),
 ("woolen scarf","wonderfully soft","horribly scratchy"),
 ("evening recital","a magnificent performance","an appalling performance"),
 ("hotel courtyard","a delightful refuge","a miserable place")] for quality,label in ((pos,1),(neg,0))],
 [(q,1) if i==0 else (a,0) for q,a in [
 ("When will the beekeeper inspect the hive?","The beekeeper will inspect the hive tomorrow."),
 ("Who repaired the cracked teapot?","The potter repaired the cracked teapot."),
 ("Can we borrow the folding ladder?","We borrowed the folding ladder."),
 ("Which cupboard contains the velvet gloves?","The narrow cupboard contains the velvet gloves."),
 ("Has the librarian catalogued the atlas?","The librarian has catalogued the atlas."),
 ("Where did the jeweler place the brooch?","The jeweler placed the brooch on a tray."),
 ("Will the mason restore the archway?","The mason will restore the archway."),
 ("Did the weaver finish the linen rug?","The weaver finished the linen rug.")] for i in range(2)],
 [(f"{p} {q}",y) for p,a,b in [
 ("The blue mitten is above the marble slab.","The marble slab is below the blue mitten.","The marble slab is above the blue mitten."),
 ("The silver bell is left of the oak chest.","The oak chest is right of the silver bell.","The oak chest is left of the silver bell."),
 ("The green spool is below the crystal vase.","The crystal vase is above the green spool.","The crystal vase is below the green spool."),
 ("The red lantern is right of the straw hat.","The straw hat is left of the red lantern.","The straw hat is right of the red lantern."),
 ("The copper flask is above the gray blanket.","The gray blanket is below the copper flask.","The gray blanket is above the copper flask."),
 ("The ivory comb is left of the leather belt.","The leather belt is right of the ivory comb.","The leather belt is left of the ivory comb."),
 ("The iron key is below the paper kite.","The paper kite is above the iron key.","The paper kite is below the iron key."),
 ("The purple ribbon is right of the stone bowl.","The stone bowl is left of the purple ribbon.","The stone bowl is right of the purple ribbon.")] for q,y in ((a,1),(b,0))]]
