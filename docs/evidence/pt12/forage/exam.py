"""PT12N6 frozen English answer keys. No host completions or model imports.

SEED is local instruction, AUDIT is separate feedback, TEST is held back
until decisions are final. Every four items in these splits alternate two
plain suffixes with two spelling changes. TEACH follows classroom order
and is reserved for retrospective scoring.
"""

SEED = {
    "p": [
        ("tree", "trees"), ("bench", "benches"), ("bird", "birds"), ("berry", "berries"),
        ("chair", "chairs"), ("dress", "dresses"), ("coin", "coins"), ("lady", "ladies"),
        ("train", "trains"), ("peach", "peaches"), ("kite", "kites"), ("family", "families"),
    ],
    "v": [
        ("ask", "asked"), ("save", "saved"), ("call", "called"), ("clap", "clapped"),
        ("pull", "pulled"), ("cry", "cried"), ("kick", "kicked"), ("wave", "waved"),
        ("turn", "turned"), ("nod", "nodded"), ("sail", "sailed"), ("hurry", "hurried"),
    ],
    "g": [
        ("eat", "eating"), ("ride", "riding"), ("stand", "standing"), ("hop", "hopping"),
        ("draw", "drawing"), ("win", "winning"), ("sleep", "sleeping"), ("hide", "hiding"),
        ("teach", "teaching"), ("slide", "sliding"), ("drink", "drinking"), ("rub", "rubbing"),
    ],
    "c": [
        ("dark", "darker"), ("white", "whiter"), ("rich", "richer"), ("sad", "sadder"),
        ("strong", "stronger"), ("lucky", "luckier"), ("sweet", "sweeter"), ("ripe", "riper"),
        ("deep", "deeper"), ("fat", "fatter"), ("light", "lighter"), ("dirty", "dirtier"),
    ],
}

AUDIT = {
    "p": [
        ("door", "doors"), ("class", "classes"), ("cloud", "clouds"), ("party", "parties"),
        ("apple", "apples"), ("match", "matches"), ("boat", "boats"), ("cherry", "cherries"),
        ("ball", "balls"), ("wish", "wishes"), ("dog", "dogs"), ("country", "countries"),
    ],
    "v": [
        ("wait", "waited"), ("slip", "slipped"), ("pick", "picked"), ("change", "changed"),
        ("start", "started"), ("marry", "married"), ("pass", "passed"), ("hug", "hugged"),
        ("fill", "filled"), ("wipe", "wiped"), ("point", "pointed"), ("copy", "copied"),
    ],
    "g": [
        ("speak", "speaking"), ("jog", "jogging"), ("feel", "feeling"), ("leave", "leaving"),
        ("hold", "holding"), ("choose", "choosing"), ("send", "sending"), ("put", "putting"),
        ("build", "building"), ("beg", "begging"), ("wear", "wearing"), ("lose", "losing"),
    ],
    "c": [
        ("bright", "brighter"), ("hungry", "hungrier"), ("hard", "harder"), ("red", "redder"),
        ("warm", "warmer"), ("pale", "paler"), ("weak", "weaker"), ("funny", "funnier"),
        ("young", "younger"), ("slim", "slimmer"), ("slow", "slower"), ("wise", "wiser"),
    ],
}

TEST = {
    "p": [
        ("cup", "cups"), ("beach", "beaches"), ("horse", "horses"), ("daisy", "daisies"),
        ("pencil", "pencils"), ("bush", "bushes"), ("window", "windows"), ("library", "libraries"),
        ("shoe", "shoes"), ("kiss", "kisses"), ("flower", "flowers"), ("bunny", "bunnies"),
        ("moon", "moons"), ("lunch", "lunches"), ("car", "cars"), ("hobby", "hobbies"),
        ("drum", "drums"), ("crash", "crashes"), ("bottle", "bottles"), ("factory", "factories"),
        ("wheel", "wheels"), ("tax", "taxes"), ("cake", "cakes"), ("dictionary", "dictionaries"),
    ],
    "v": [
        ("listen", "listened"), ("invite", "invited"), ("visit", "visited"), ("skip", "skipped"),
        ("count", "counted"), ("dry", "dried"), ("check", "checked"), ("like", "liked"),
        ("park", "parked"), ("wrap", "wrapped"), ("yell", "yelled"), ("reply", "replied"),
        ("touch", "touched"), ("chase", "chased"), ("shout", "shouted"), ("trim", "trimmed"),
        ("rest", "rested"), ("spy", "spied"), ("join", "joined"), ("arrive", "arrived"),
        ("hunt", "hunted"), ("tap", "tapped"), ("climb", "climbed"), ("empty", "emptied"),
    ],
    "g": [
        ("find", "finding"), ("shake", "shaking"), ("bring", "bringing"), ("spin", "spinning"),
        ("throw", "throwing"), ("set", "setting"), ("know", "knowing"), ("wake", "waking"),
        ("sweep", "sweeping"), ("prove", "proving"), ("fall", "falling"), ("pin", "pinning"),
        ("grow", "growing"), ("rip", "ripping"), ("meet", "meeting"), ("shine", "shining"),
        ("break", "breaking"), ("bite", "biting"), ("hear", "hearing"), ("drag", "dragging"),
        ("reach", "reaching"), ("hum", "humming"), ("sell", "selling"), ("trade", "trading"),
    ],
    "c": [
        ("cool", "cooler"), ("cute", "cuter"), ("thick", "thicker"), ("flat", "flatter"),
        ("quick", "quicker"), ("silly", "sillier"), ("soft", "softer"), ("tame", "tamer"),
        ("clear", "clearer"), ("dim", "dimmer"), ("loud", "louder"), ("noisy", "noisier"),
        ("smart", "smarter"), ("strange", "stranger"), ("rough", "rougher"), ("fit", "fitter"),
        ("sharp", "sharper"), ("lazy", "lazier"), ("smooth", "smoother"), ("rare", "rarer"),
        ("tough", "tougher"), ("mad", "madder"), ("poor", "poorer"), ("pretty", "prettier"),
    ],
}

TEACH = {
    "p": [
        ("book", "books"), ("river", "rivers"), ("spoon", "spoons"), ("garden", "gardens"),
        ("desk", "desks"), ("lamp", "lamps"), ("star", "stars"), ("road", "roads"),
        ("bus", "buses"), ("glass", "glasses"), ("box", "boxes"), ("fox", "foxes"),
        ("church", "churches"), ("brush", "brushes"), ("watch", "watches"), ("dish", "dishes"),
        ("city", "cities"), ("baby", "babies"), ("puppy", "puppies"), ("story", "stories"),
        ("day", "days"), ("toy", "toys"), ("key", "keys"), ("boy", "boys"),
    ],
    "v": [
        ("jump", "jumped"), ("work", "worked"), ("paint", "painted"), ("help", "helped"),
        ("clean", "cleaned"), ("look", "looked"), ("play", "played"), ("stay", "stayed"),
        ("love", "loved"), ("hope", "hoped"), ("dance", "danced"), ("smile", "smiled"),
        ("close", "closed"), ("bake", "baked"), ("move", "moved"), ("live", "lived"),
        ("try", "tried"), ("study", "studied"), ("carry", "carried"), ("worry", "worried"),
        ("stop", "stopped"), ("drop", "dropped"), ("plan", "planned"), ("grab", "grabbed"),
    ],
    "g": [
        ("walk", "walking"), ("talk", "talking"), ("sing", "singing"), ("cook", "cooking"),
        ("rain", "raining"), ("push", "pushing"), ("wash", "washing"), ("enjoy", "enjoying"),
        ("make", "making"), ("drive", "driving"), ("write", "writing"), ("take", "taking"),
        ("smile", "smiling"), ("use", "using"), ("come", "coming"), ("give", "giving"),
        ("run", "running"), ("sit", "sitting"), ("cut", "cutting"), ("swim", "swimming"),
        ("shop", "shopping"), ("get", "getting"), ("hit", "hitting"), ("dig", "digging"),
    ],
    "c": [
        ("tall", "taller"), ("fast", "faster"), ("short", "shorter"), ("cold", "colder"),
        ("old", "older"), ("cheap", "cheaper"), ("high", "higher"), ("long", "longer"),
        ("wide", "wider"), ("large", "larger"), ("nice", "nicer"), ("safe", "safer"),
        ("late", "later"), ("close", "closer"), ("brave", "braver"), ("fine", "finer"),
        ("big", "bigger"), ("hot", "hotter"), ("thin", "thinner"), ("wet", "wetter"),
        ("happy", "happier"), ("heavy", "heavier"), ("easy", "easier"), ("busy", "busier"),
    ],
}
