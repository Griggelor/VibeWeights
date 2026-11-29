"""Fresh three-domain perception holdouts, not used in projection or head fitting."""
from probe_broader_competence import relation_cases
GOALS=((0,),(1,),(2,),(0,1),(0,2),(1,2),(0,1,2))
PHRASES=[
 ('the evaluative tone of the first passage','whether the next passage seeks a reply','whether the final spatial statement is entailed'),
 ('the opening narrator’s satisfaction','the interrogative nature of the middle utterance','the logical validity of the closing relation'),
 ('positive or negative judgment in the earliest text','whether the second text asks something','whether the concluding spatial assertion follows from its premise'),
 ('the emotional attitude expressed first','the assertion or inquiry expressed second','the consistency of the third pair of spatial descriptions')]
FINAL_INSTRUCTIONS=[['Identify '+ '; also identify '.join(row[i] for i in g)+'.' for row in PHRASES] for g in GOALS]
FINAL_TEXTS=[
 [('The cooper crafted an exceptionally beautiful barrel.',1),('The cooper crafted an appallingly leaky barrel.',0),
  ('Our visit to the botanical conservatory was delightful.',1),('Our visit to the botanical conservatory was dreadful.',0),
  ('The woollen blanket was exceptionally comfortable.',1),('The woollen blanket was scratchy and uncomfortable.',0),
  ('The architect designed a stunning entrance hall.',1),('The architect designed an ugly entrance hall.',0)],
 [('When will the falconer return to the meadow?',1),('The falconer will return to the meadow tomorrow.',0),
  ('Who collected the fallen pears?',1),('The gardener collected the fallen pears.',0),
  ('Can we borrow the folding ladder?',1),('We borrowed the folding ladder.',0),
  ('Which cabinet contains the carving tools?',1),('The tall cabinet contains the carving tools.',0)],
 relation_cases([
 ('The orange ribbon is above the white envelope.','The white envelope is below the orange ribbon.','The white envelope is above the orange ribbon.'),
 ('The brass key is left of the oak chest.','The oak chest is right of the brass key.','The oak chest is left of the brass key.'),
 ('The grey bucket is below the pine plank.','The pine plank is above the grey bucket.','The pine plank is below the grey bucket.'),
 ('The green scarf is right of the leather gloves.','The leather gloves are left of the green scarf.','The leather gloves are right of the green scarf.')])]
