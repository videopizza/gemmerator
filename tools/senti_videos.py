"""Reads the public list of videos of the Senti Cocca YouTube channel and links each episode (EPxx) to its video.
No AI, no keys. Existing links are kept: the list only shows the latest videos."""
import json, re, sys, time, urllib.request, xml.etree.ElementTree as ET
URL = 'https://www.youtube.com/feeds/videos.xml?channel_id=UCeVo5ztAaY0kPXai-ckQ9xQ'
F = 'senti-videos.json'
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}

def episodes(xml):
    out = {}
    for e in ET.fromstring(xml).findall('a:entry', NS):
        title, vid = e.findtext('a:title', '', NS), e.findtext('yt:videoId', '', NS)
        link = e.find('a:link', NS)
        if link is not None and '/shorts/' in link.get('href', ''): continue
        m = re.search(r'SENTI COCCA\s+EP\s*0*(\d+)', title, re.I)
        if m and re.fullmatch(r'[\w-]{11}', vid): out.setdefault(m.group(1), vid)
    return out

def read():
    """YouTube sometimes answers with an error for a while: try a few times, then leave it to the next run."""
    for n in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'gemmerator (github.com/videopizza/gemmerator)'}), timeout=30).read()
        except OSError as e:
            print('try', n + 1, e, flush=True)
            if n < 4: time.sleep(20)

if __name__ == '__main__':
    xml = open(sys.argv[1], 'rb').read() if len(sys.argv) > 1 else read()
    if not xml: print('::warning::YouTube is not answering, next try in a few hours'); sys.exit()
    found, old = episodes(xml), json.load(open(F))
    new = {**found, **old}
    print('in the list:', sorted(found, key=int), '| new:', sorted(set(new) - set(old), key=int) or 'none')
    if new != old: json.dump(dict(sorted(new.items(), key=lambda x: int(x[0]))), open(F, 'w'), indent=1); open(F, 'a').write('\n')
