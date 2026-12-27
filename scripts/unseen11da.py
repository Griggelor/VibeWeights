"""PT11DA fixed English word holdout, lower pole first for each supplied topic.

Whole words are absent from CS, CV and CW. Related forms are intentional.
Shared spelling does not guarantee shared tokenizer IDs. The supplied topic
disambiguates the intended sense. No donor vocabulary or scores were used.
"""

UNSEEN = {
    'temperature': (['subfreezing', 'colder', 'chillier', 'frostbitten'],
                    ['overheated', 'hotter', 'warmer', 'superheated']),
    'speed': (['slowly', 'sluggishly', 'unhurriedly', 'ploddingly'],
              ['quickly', 'rapidly', 'swiftly', 'speedily']),
    'size': (['smaller', 'tiniest', 'smallish', 'undersize'],
             ['bigger', 'largest', 'largish', 'oversize']),
    'volume': (['quietly', 'softly', 'silently', 'noiselessly'],
               ['loudly', 'noisily', 'deafeningly', 'thunderously']),
}
