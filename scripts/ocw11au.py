"""Public MIT OpenCourseWare materials for the non-commercial education trial."""
from concurrent.futures import ThreadPoolExecutor
from html import unescape
import re
import urllib.request
from urllib.parse import urljoin, urlsplit

COURSES = ('18-06-linear-algebra-spring-2010',
           '6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016',
           '14-01sc-principles-of-microeconomics-fall-2011')
BASE = 'https://ocw.mit.edu/courses/'


def fetch(url, limit=8_000_000):
    with urllib.request.urlopen(url, timeout=40) as response:
        data = response.read(limit+1)
    if len(data)>limit:
        raise ValueError('oversize resource')
    return data.decode('utf-8-sig',errors='replace')


def resources(course):
    page = BASE + course + '/download/'
    raw = fetch(page)
    links = [urljoin(page,unescape(x)) for x in re.findall(r'href=["\x27]([^"\x27]+)',raw)]
    refs = list(dict.fromkeys(x for x in links if x.startswith(BASE+course+'/resources/')))
    return refs, links


def inspect(course):
    refs,links=resources(course)
    print(course,len(refs),[x for x in refs if 'lec' in x][:3], [x for x in links if 'archive.org/' in x][:2])
    sample = next((x for x in refs if 'lecture-1-' in x),refs[0])
    raw=fetch(sample)
    print(sample,[s.strip()[:360] for s in raw.splitlines() if any(k in s.lower() for k in ('.srt','.vtt','transcript','archive.org/','.mp4'))][:20])


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(inspect,COURSES))
