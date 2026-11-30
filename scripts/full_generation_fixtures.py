"""dev95 fresh balanced evaluation, never included in practice."""
from probe_three_domain_population import GOALS
PHRASES=[
 ("the first remark's positive or negative appraisal","the presence of an information request in the middle remark","the validity of the final positional conclusion"),
 ("the evaluative tone of the initial sentence","whether the next sentence is interrogative","the correctness of the last spatial deduction"),
 ("the first speaker's approval or disapproval","whether the second speaker asks a question","whether the last relative location follows"),
 ("the favorable character of the opening opinion","the query status of the central sentence","the consistency of the concluding location")]
INSTRUCTIONS=[["Assess "+" and ".join(row[i] for i in g)+"." for row in PHRASES] for g in GOALS]
TEXTS=[
 [(f"The {subject} was {quality}.",label) for subject,pos,neg in [
 ("glass sculpture","magnificent","dreadful"),("plum preserve","wonderfully tasty","utterly foul"),
 ("harbor excursion","delightful","miserable"),("linen curtain","exquisite","awful"),
 ("cello recital","masterful","atrocious"),("maple desk","beautiful","ugly"),
 ("peach sorbet","refreshingly delicious","inedibly sour"),("evening lecture","engrossing","tedious")] for quality,label in ((pos,1),(neg,0))],
 [(v,y) for q,a in [
 ("Where did the beekeeper leave the veil?","The beekeeper left the veil in the shed."),
 ("Who folded the yellow parasol?","The usher folded the yellow parasol."),
 ("Can we examine the bronze compass?","We examined the bronze compass."),
 ("Which drawer contains the spare needles?","The upper drawer contains the spare needles."),
 ("Has the sailor checked the anchor?","The sailor checked the anchor."),
 ("When will the florist deliver the lilies?","The florist will deliver the lilies tomorrow."),
 ("Will the baker decorate the tart?","The baker will decorate the tart."),
 ("Did the weaver mend the tapestry?","The weaver mended the tapestry.")] for v,y in ((q,1),(a,0))],
 [(f"{p} {q}",y) for p,a,b in [
 ("The jade bead is above the felt mat.","The felt mat is below the jade bead.","The felt mat is above the jade bead."),
 ("The tin whistle is left of the leather pouch.","The leather pouch is right of the tin whistle.","The leather pouch is left of the tin whistle."),
 ("The amber stone is below the glass jar.","The glass jar is above the amber stone.","The glass jar is below the amber stone."),
 ("The cedar plank is right of the silk ribbon.","The silk ribbon is left of the cedar plank.","The silk ribbon is right of the cedar plank."),
 ("The white feather is above the copper coin.","The copper coin is below the white feather.","The copper coin is above the white feather."),
 ("The iron hook is left of the blue vase.","The blue vase is right of the iron hook.","The blue vase is left of the iron hook."),
 ("The violet petal is below the straw hat.","The straw hat is above the violet petal.","The straw hat is below the violet petal."),
 ("The black pebble is right of the cream bowl.","The cream bowl is left of the black pebble.","The cream bowl is right of the black pebble.")] for q,y in ((a,1),(b,0))]]
