import urllib.request, tarfile, os, io
url = 'https://registry.npmjs.org/stockfish/-/stockfish-19.0.1.tgz'
os.makedirs('web/sf', exist_ok=True)
print('Downloading about 160 MB, please wait...')
data = urllib.request.urlopen(url).read()
print('Downloaded', len(data), 'bytes')
t = tarfile.open(fileobj=io.BytesIO(data), mode='r:gz')
for x in ('js', 'wasm'):
    name = 'package/bin/stockfish-19-lite-single.' + x
    open('web/sf/stockfish-19-lite-single.' + x, 'wb').write(t.extractfile(name).read())
for f in os.listdir('web/sf'):
    print(f, os.path.getsize('web/sf/' + f))