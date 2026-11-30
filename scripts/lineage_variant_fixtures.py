"""Independent dev88 held texts, never used in practice."""
from probe_three_domain_population import GOALS
PHRASES=[
 ("the evaluative tone of the opening sentence","the inquiry status of the next sentence","whether the final spatial statement is entailed"),
 ("the first speaker's favorable or unfavorable appraisal","whether the following statement seeks an answer","the validity of the spatial conclusion"),
 ("the sentiment expressed in the initial excerpt","the interrogative character of the middle excerpt","the consistency of the last spatial inference"),
 ("approval or displeasure in the first account","whether the second account poses a question","whether the final spatial claim follows from its premise")]
INSTRUCTIONS=[["Classify "+" together with ".join(row[i] for i in g)+"." for row in PHRASES] for g in GOALS]
TEXTS=[
 [(f"The {subject} was {quality}.",label) for subject,pos,neg in [
 ("ceramic mosaic","stunningly beautiful","stunningly ugly"),
 ("island ferry crossing","extremely pleasant","extremely unpleasant"),
 ("new raincoat","marvelously effective","utterly ineffective"),
 ("repaired accordion","a brilliant success","a miserable failure"),
 ("apricot tart","fantastically tasty","horrendously bitter"),
 ("linen cushion","wonderfully comfortable","terribly uncomfortable"),
 ("chamber concert","a superb performance","a dreadful performance"),
 ("village guesthouse","a delightful retreat","a depressing place")] for quality,label in ((pos,1),(neg,0))],
 [(v,y) for q,a in [
 ("When will the florist deliver the tulips?","The florist will deliver the tulips tomorrow."),
 ("Who decorated the wooden sleigh?","The painter decorated the wooden sleigh."),
 ("Can we use the spare flashlight?","We used the spare flashlight."),
 ("Which drawer contains the silver buttons?","The shallow drawer contains the silver buttons."),
 ("Has the baker sliced the rye loaf?","The baker has sliced the rye loaf."),
 ("Where did the geologist store the fossils?","The geologist stored the fossils in a cabinet."),
 ("Will the plumber replace the brass tap?","The plumber will replace the brass tap."),
 ("Did the sculptor finish the sandstone bust?","The sculptor finished the sandstone bust.")] for v,y in ((q,1),(a,0))],
 [(f"{p} {q}",y) for p,a,b in [
 ("The yellow bead is above the bamboo mat.","The bamboo mat is below the yellow bead.","The bamboo mat is above the yellow bead."),
 ("The bronze medal is left of the denim bag.","The denim bag is right of the bronze medal.","The denim bag is left of the bronze medal."),
 ("The black glove is below the glass jar.","The glass jar is above the black glove.","The glass jar is below the black glove."),
 ("The pink eraser is right of the wooden ruler.","The wooden ruler is left of the pink eraser.","The wooden ruler is right of the pink eraser."),
 ("The steel mug is above the striped towel.","The striped towel is below the steel mug.","The striped towel is above the steel mug."),
 ("The blue pencil is left of the clay plate.","The clay plate is right of the blue pencil.","The clay plate is left of the blue pencil."),
 ("The brass ring is below the felt hat.","The felt hat is above the brass ring.","The felt hat is below the brass ring."),
 ("The green sock is right of the leather pouch.","The leather pouch is left of the green sock.","The leather pouch is right of the green sock.")] for q,y in ((a,1),(b,0))]]
