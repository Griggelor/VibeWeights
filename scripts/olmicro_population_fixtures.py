"""Fresh balanced language items and latent instruction phrases for dev102."""
PHRASES=[
 (("the approval expressed by passage A","whether passage B asks for information","whether the spatial deduction in C is sound"),
  ("whether binary sequence A contains an odd number of ones","whether binary sequence B contains an odd number of ones","whether binary sequence C contains an odd number of ones")),
 (("the favorable assessment in A","the question form of B","the correctness of the location conclusion in C"),
  ("odd parity in the first bit sequence","odd parity in the middle bit sequence","odd parity in the last bit sequence")),
 (("the approving character of the opening utterance","whether the next utterance is an inquiry","whether the concluding spatial assertion follows"),
  ("the oddness of the first binary sequence's one count","the oddness of the second binary sequence's one count","the oddness of the third binary sequence's one count")),
 (("whether the first passage voices satisfaction","whether the central passage requests an answer","whether the last positional inference is valid"),
  ("whether the count of ones in sequence A is odd","whether the count of ones in sequence B is odd","whether the count of ones in sequence C is odd"))]
TEXTS=[
 [(f"The {subject} was {quality}.",y) for subject,p,n in [
 ("ceramic mosaic","remarkably elegant","hideous"),("apricot tart","exceptionally delicious","disgusting"),
 ("forest retreat","glorious","depressing"),("woolen scarf","sumptuously soft","painfully scratchy"),
 ("violin quartet","breathtaking","unbearable"),("walnut bookshelf","impeccably crafted","shoddily assembled"),
 ("lemon custard","divine","revolting"),("museum exhibition","captivating","dreary")] for quality,y in ((p,1),(n,0))],
 [(v,y) for q,a in [
 ("Where did the potter place the glaze?","The potter placed the glaze on the shelf."),
 ("Who washed the striped apron?","The assistant washed the striped apron."),
 ("Could we inspect the brass sextant?","We inspected the brass sextant."),
 ("Which basket holds the ripe pears?","The wicker basket holds the ripe pears."),
 ("Has the tailor pressed the jacket?","The tailor pressed the jacket."),
 ("When will the carpenter finish the bench?","The carpenter will finish the bench tomorrow."),
 ("Will the gardener prune the roses?","The gardener will prune the roses."),
 ("Did the mechanic replace the gasket?","The mechanic replaced the gasket.")] for v,y in ((q,1),(a,0))],
 [(f"{p} {q}",y) for p,a,b in [
 ("The sapphire ring is above the velvet cushion.","The velvet cushion is below the sapphire ring.","The velvet cushion is above the sapphire ring."),
 ("The silver thimble is left of the cotton spool.","The cotton spool is right of the silver thimble.","The cotton spool is left of the silver thimble."),
 ("The marble sphere is below the oak frame.","The oak frame is above the marble sphere.","The oak frame is below the marble sphere."),
 ("The pine cone is right of the brass bell.","The brass bell is left of the pine cone.","The brass bell is right of the pine cone."),
 ("The ivory comb is above the purple scarf.","The purple scarf is below the ivory comb.","The purple scarf is above the ivory comb."),
 ("The steel key is left of the red jug.","The red jug is right of the steel key.","The red jug is left of the steel key."),
 ("The golden leaf is below the canvas bag.","The canvas bag is above the golden leaf.","The canvas bag is below the golden leaf."),
 ("The gray shell is right of the green plate.","The green plate is left of the gray shell.","The green plate is right of the gray shell.")] for q,y in ((a,1),(b,0))]]
