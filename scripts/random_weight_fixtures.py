"""Independent dev90 evaluation only, no learning data."""
from probe_three_domain_population import GOALS
PHRASES=[
 ("the favorable or unfavorable judgment in the first utterance","whether the second utterance requests information","the truth of the final relative-position inference"),
 ("the attitude conveyed by the opening remark","whether the middle remark is a query","whether the concluding spatial assertion is valid"),
 ("approval expressed by the first speaker","the question form of the second statement","the entailment of the last location statement"),
 ("the polarity of the first evaluation","the interrogative nature of the next message","the agreement of the final spatial statement with the given relation")]
INSTRUCTIONS=[["Determine "+" and ".join(row[i] for i in g)+"." for row in PHRASES] for g in GOALS]
TEXTS=[
 [(f"The {subject} was {quality}.",label) for subject,pos,neg in [
 ("paper lantern","splendid","hideous"),("walnut cabinet","beautifully crafted","badly made"),
 ("mountain cabin","exceptionally cozy","unbearably cold"),("orange marmalade","delicious","disgusting"),
 ("morning ballet","brilliant","abysmal"),("garden bench","wonderfully sturdy","hopelessly flimsy"),
 ("wool blanket","superbly soft","painfully scratchy"),("museum exhibit","utterly fascinating","utterly boring")] for quality,label in ((pos,1),(neg,0))],
 [(v,y) for q,a in [
 ("Where will the tailor hang the coat?","The tailor will hang the coat upstairs."),
 ("Who polished the copper kettle?","The apprentice polished the copper kettle."),
 ("Can we borrow the folding stool?","We borrowed the folding stool."),
 ("Which box holds the violet ribbons?","The small box holds the violet ribbons."),
 ("Has the gardener watered the orchids?","The gardener has watered the orchids."),
 ("When did the librarian catalogue the atlas?","The librarian catalogued the atlas yesterday."),
 ("Will the carpenter repair the oak gate?","The carpenter will repair the oak gate."),
 ("Did the potter glaze the blue bowl?","The potter glazed the blue bowl.")] for v,y in ((q,1),(a,0))],
 [(f"{p} {q}",y) for p,a,b in [
 ("The ivory comb is above the satin scarf.","The satin scarf is below the ivory comb.","The satin scarf is above the ivory comb."),
 ("The silver brooch is left of the wicker basket.","The wicker basket is right of the silver brooch.","The wicker basket is left of the silver brooch."),
 ("The purple button is below the tin box.","The tin box is above the purple button.","The tin box is below the purple button."),
 ("The wooden spoon is right of the porcelain cup.","The porcelain cup is left of the wooden spoon.","The porcelain cup is right of the wooden spoon."),
 ("The red candle is above the wool cap.","The wool cap is below the red candle.","The wool cap is above the red candle."),
 ("The brass key is left of the marble tile.","The marble tile is right of the brass key.","The marble tile is left of the brass key."),
 ("The green leaf is below the cotton shirt.","The cotton shirt is above the green leaf.","The cotton shirt is below the green leaf."),
 ("The orange shell is right of the stone dish.","The stone dish is left of the orange shell.","The stone dish is right of the orange shell.")] for q,y in ((a,1),(b,0))]]
