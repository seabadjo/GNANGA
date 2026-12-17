# Télécharge une partie de VS Chamber Orchestra 2 CE (CC0) : cuivres, cordes, percussions + fichiers .sfz
import json, os, sys, urllib.request, concurrent.futures as cf

DEST = r'C:\Users\Yao\Documents\Gnanga_sons\vsco2'
GARDER = ('Brass/F Horn/', 'Brass/Tenor Trombone/', 'Brass/Tuba/', 'Strings/Cello Section/',
          'Strings/Violin Section/', 'Strings/Viola Section/', 'Strings/Solo Contrabass/',
          'Percussion/', 'VSCO 1 Percussion/drums/')
tree = json.load(urllib.request.urlopen('https://api.github.com/repos/sgossner/VSCO-2-CE/git/trees/1.1.0?recursive=1'))['tree']
fichiers = [t for t in tree if t['type'] == 'blob' and (t['path'].endswith('.sfz') or
            (t['path'].startswith(GARDER) and not t['path'].startswith('Percussion/temp/')))]
total = sum(t['size'] for t in fichiers)
print(len(fichiers), 'fichiers', round(total / 2**20), 'Mo', flush=True)

def get(t):
    out = os.path.join(DEST, *t['path'].split('/'))
    if os.path.exists(out) and os.path.getsize(out) == t['size']:
        return 0
    os.makedirs(os.path.dirname(out), exist_ok=True)
    url = 'https://raw.githubusercontent.com/sgossner/VSCO-2-CE/1.1.0/' + urllib.request.quote(t['path'])
    for essai in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=120).read()
            if len(data) == t['size']:
                open(out, 'wb').write(data); return 0
        except Exception as e:
            err = e
    print('ECHEC', t['path'], flush=True); return 1

with cf.ThreadPoolExecutor(8) as ex:
    echecs = sum(ex.map(get, fichiers))
print('termine, echecs:', echecs)
