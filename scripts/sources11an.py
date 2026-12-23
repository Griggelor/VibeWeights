"""Audit disjoint media and keep only combined attestations in the logs."""
import hashlib
import json
from material11an import material, SOURCE, TARGET, require


def attest(stage):
    *splits,meta = material(stage)
    photos = set(meta.pop('image_sha256'))
    require(len(photos)==720, 'duplicate picture')
    meta['photos'] = hashlib.sha256(''.join(sorted(photos)).encode()).hexdigest()
    meta['sizes'] = [[len(y) for x,y in split] for split in splits]
    require(meta['sizes']==[[n]*3 for n in (384,48,96,192)],'unexpected size')
    if stage:
        require(set(meta['activity_classes']).isdisjoint(SOURCE+TARGET),'prior motion')
    return photos,meta


if __name__ == '__main__':
    a,b = map(attest,(0,1))
    require(a[0].isdisjoint(b[0]),'repeated photos')
    print('PT11AN SOURCES',json.dumps(dict(first=a[1],second=b[1]),allow_nan=False))
