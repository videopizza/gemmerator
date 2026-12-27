"""Reads the public list of videos of the Senti Cocca YouTube channel and links each episode (EPxx) to its video.
No AI, no keys. Existing links are kept: the list only shows the latest videos."""
import json, re, sys, urllib.request, xml.etree.ElementTree as ET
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

if __name__ == '__main__':
    xml = open(sys.argv[1], 'rb').read() if len(sys.argv) > 1 else urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'gemmerator (github.com/videopizza/gemmerator)'}), timeout=30).read()
    found, old = episodes(xml), json.load(open(F))
    new = {**found, **old}
    print('in the list:', sorted(found, key=int), '| new:', sorted(set(new) - set(old), key=int) or 'none')
    if new != old: json.dump(dict(sorted(new.items(), key=lambda x: int(x[0]))), open(F, 'w'), indent=1); open(F, 'a').write('\n')
