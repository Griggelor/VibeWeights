"""dev84 independent evaluation inputs; never used for learning."""
from probe_three_domain_population import GOALS
PHRASES=[
 ("the emotional judgment conveyed by the first excerpt","whether the second passage is an inquiry","whether the spatial conclusion in the third excerpt is implied"),
 ("the favorable or hostile assessment in the opening sentence","the interrogative nature of the next sentence","whether the final spatial statement is a valid inference"),
 ("the positive or negative attitude expressed initially","whether the intervening utterance is a request for an answer","the validity of the final spatial implication"),
 ("the writer's approval or disapproval in the initial excerpt","the question or declarative status of the next excerpt","whether the spatial premise supports the final claim")]
INSTRUCTIONS=[["Assess "+" alongside ".join(row[i] for i in g)+"." for row in PHRASES] for g in GOALS]
TEXTS=[
 [("The calligrapher's illuminated manuscript was exquisite.",1),("The calligrapher's illuminated manuscript was atrocious.",0),
  ("The moonlit canoe trip was immensely enjoyable.",1),("The moonlit canoe trip was utterly horrible.",0),
  ("The rebuilt observatory was a magnificent achievement.",1),("The rebuilt observatory was a disastrous failure.",0),
  ("The embroidered tapestry was astonishingly lovely.",1),("The embroidered tapestry was astonishingly hideous.",0),
  ("The homemade plum preserve tasted wonderful.",1),("The homemade plum preserve tasted disgusting.",0),
  ("The new hiking socks were exceptionally comfortable.",1),("The new hiking socks were unbearably uncomfortable.",0),
  ("The restored harpsichord sounded sublime.",1),("The restored harpsichord sounded awful.",0),
  ("The mountain lodge served an excellent breakfast.",1),("The mountain lodge served an appalling breakfast.",0)],
 [("When does the bookbinder expect the delivery?",1),("The bookbinder expects the delivery on Friday.",0),
  ("Who polished the brass astrolabe?",1),("The curator polished the brass astrolabe.",0),
  ("Can the surveyor borrow the red compass?",1),("The surveyor borrowed the red compass.",0),
  ("Which shelf contains the ivory chess pieces?",1),("The lowest shelf contains the ivory chess pieces.",0),
  ("Has the potter fired the blue bowl?",1),("The potter has fired the blue bowl.",0),
  ("Where did the tailor store the silk thread?",1),("The tailor stored the silk thread in a basket.",0),
  ("Will the carpenter repair the cedar gate?",1),("The carpenter will repair the cedar gate.",0),
  ("Did the botanist photograph the wild orchid?",1),("The botanist photographed the wild orchid.",0)],
 [(f"{p} {q}",y) for p,a,b in [
  ("The violet notebook is above the rattan tray.","The rattan tray is below the violet notebook.","The rattan tray is above the violet notebook."),
  ("The tin whistle is left of the wicker basket.","The wicker basket is right of the tin whistle.","The wicker basket is left of the tin whistle."),
  ("The jade pendant is below the linen curtain.","The linen curtain is above the jade pendant.","The linen curtain is below the jade pendant."),
  ("The brass compass is right of the cotton pouch.","The cotton pouch is left of the brass compass.","The cotton pouch is right of the brass compass."),
  ("The chalk tablet is above the copper basin.","The copper basin is below the chalk tablet.","The copper basin is above the chalk tablet."),
  ("The velvet cushion is left of the ebony cane.","The ebony cane is right of the velvet cushion.","The ebony cane is left of the velvet cushion."),
  ("The silver thimble is below the canvas bag.","The canvas bag is above the silver thimble.","The canvas bag is below the silver thimble."),
  ("The clay figurine is right of the wool blanket.","The wool blanket is left of the clay figurine.","The wool blanket is right of the clay figurine.")] for q,y in ((a,1),(b,0))]]
