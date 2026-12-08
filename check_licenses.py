from bs4 import BeautifulSoup
import requests
import json
from urllib.parse import urlsplit,urlunsplit
import datetime
import hashlib

def download(url, file):
    with open(file, 'wb') as f:
        r = requests.get(url)
        f.write( r.content )

def digest_url(url):
    req = requests.get(url)
    req.raise_for_status()

    hash = hashlib.sha256()
    start = True
    for line in req.iter_lines():
        # ord(',') = 44
        if start and line[0] == 44:
            continue
        start = False
        hash.update(line)
    return hash.hexdigest()


def convert(url):
    u = urlsplit(url)
    u = u._replace(query='format=csv')._replace(path=u.path.replace('/edit','/export'))
    return urlunsplit(u)


if __name__ == '__main__':
    with open('licenses_link.json') as f:
        prev = json.load(f)


    r         = requests.get('https://sites.google.com/view/agilitycpcportugal/p%C3%A1gina-inicial')
    soup      = BeautifulSoup(r.text,features="lxml")
    curr_link = soup.find_all(attrs={'aria-label':'Licenças'})[1]['href']

    if prev['link'] != curr_link or (digest := digest_url(convert(curr_link))) != prev['digest']:
        print("AVISO: Novo ficheiro de licencas!!")
        print()
        print(curr_link)
        
        download(convert(curr_link), f'licenses-{datetime.date.today()}.csv')
        with open('licenses_link.json','w') as f:
            prev['link'] = curr_link
            prev['digest'] = digest
            json.dump(prev, f, indent=2)



