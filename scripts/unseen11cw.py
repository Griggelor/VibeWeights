"""PT11CW fixed English word holdout, lower pole first for each supplied topic.

Unseen means absent as whole words from CS and CV. The donor may have seen
these words or related forms. Some adjectives and participles have other
senses outside the stated topic. This small, hand-picked set tests lexical
direction only, with no sentence context or automatic topic selection.
"""

UNSEEN = {
    'temperature': (['nippy', 'polar', 'frozen', 'shivery'],
                    ['broiling', 'blazing', 'roasting', 'steaming']),
    'speed': (['ambling', 'trudging', 'lagging', 'slothful'],
              ['fleet', 'zippy', 'sprinting', 'zooming']),
    'size': (['teeny', 'wee', 'mini', 'infinitesimal'],
             ['jumbo', 'mammoth', 'humongous', 'oversized']),
    'volume': (['muffled', 'whispered', 'murmuring', 'rustling'],
               ['boisterous', 'bellowing', 'shrieking', 'screaming']),
}
