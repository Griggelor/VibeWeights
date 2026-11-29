"""Independent final examples for blind fragment evolution; selection is separate."""
from probe_broader_competence import relation_cases
from probe_three_domain_population import GOALS
PHRASES=[
 ('the first speaker’s evaluation','whether the next speaker is asking for information','whether the final spatial statement is a valid consequence'),
 ('approval or dissatisfaction in the introductory account','inquiry versus report in the middle account','whether the last relation follows from the described premise'),
 ('the affective polarity of passage one','the question status of passage two','the truth of the inference in passage three'),
 ('how favorably the opening text describes its subject','whether the intervening utterance solicits an answer','whether the closing spatial descriptions agree logically')]
FINAL_INSTRUCTIONS=[['Return '+ ' and also '.join(row[i] for i in g)+'.' for row in PHRASES] for g in GOALS]
FINAL_TEXTS=[
 [('The bookbinder repaired the atlas with remarkable care.',1),('The bookbinder ruined the atlas with careless work.',0),
  ('Our walk through the heather was wonderfully peaceful.',1),('Our walk through the heather was utterly exhausting.',0),
  ('The sculptor’s new exhibition was magnificent.',1),('The sculptor’s new exhibition was disappointing.',0),
  ('The kitchen renovation was an outstanding success.',1),('The kitchen renovation was a frustrating disaster.',0)],
 [('When will the beekeeper inspect the second hive?',1),('The beekeeper will inspect the second hive at dawn.',0),
  ('Who polished the bronze door handle?',1),('The custodian polished the bronze door handle.',0),
  ('Can we borrow the smaller garden cart?',1),('We borrowed the smaller garden cart.',0),
  ('Which cupboard contains the folded napkins?',1),('The corner cupboard contains the folded napkins.',0)],
 relation_cases([
 ('The ivory button is above the purple notebook.','The purple notebook is below the ivory button.','The purple notebook is above the ivory button.'),
 ('The copper pot is left of the wicker basket.','The wicker basket is right of the copper pot.','The wicker basket is left of the copper pot.'),
 ('The blue vase is below the wooden clock.','The wooden clock is above the blue vase.','The wooden clock is below the blue vase.'),
 ('The silver comb is right of the yellow towel.','The yellow towel is left of the silver comb.','The yellow towel is right of the silver comb.')])]
