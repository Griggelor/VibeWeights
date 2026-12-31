"""Count structure of the original annotations. No comments, handles or IDs in output."""
import csv
from collections import Counter
import sys
from pathlib import Path


def survey(root):
    counts, records, sizes = Counter(), {}, Counter()
    for part in range(1,4):
        with (root/f'goemotions_{part}.csv').open(encoding='utf-8-sig',newline='') as f:
            data = csv.DictReader(f)
            labels = data.fieldnames[9:]
            if len(labels) != 28:
                raise ValueError('unexpected label count')
            for item in data:
                counts['rows'] += 1
                who = item['author'].strip().casefold()
                link = item['link_id'].strip()
                if who in ('','[deleted]','[removed]','none','null','nan','deleted','automoderator') or not link:
                    counts['absent'] += 1
                    continue
                author, thread, ratings = records.setdefault(item['id'], (who,link,{}))
                if (author, thread) != (who, link):
                    counts['inconsistent'] += 1
                if item['rater_id'] in ratings:
                    counts['repeat'] += 1
                ratings[item['rater_id']] = [j for j,k in enumerate(labels) if item[k] == '1']
    authors, topics = set(),set()
    for author,thread,ratings in records.values():
        hits = Counter(k for choices in ratings.values() for k in choices)
        agreed = [k for k in hits if hits[k] >= 2]
        if len(agreed) != 1:
            continue
        if author in authors or thread in topics:
            counts['not_unique'] += 1
            continue
        authors.add(author)
        topics.add(thread)
        sizes[agreed[0]] += 1
    print('SURVEY totals',len(records), sorted(counts.items()))
    print('SURVEY distinct authors and threads',len(authors), [sizes[k] for k in range(28)])


if __name__ == '__main__':
    survey(Path(sys.argv[1]))
