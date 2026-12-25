# -*- coding: utf-8 -*-
"""Mesures des sons (sans jamais les modifier) : recensement, ondes, spectres, empreintes.

    python _site/medias.py            → cache/sources.json, cache/analyses.json, cache/spectres/<id>.b64

Chaque son est reconnu par son empreinte SHA-256 : renommer un tiroir ne fait rien recalculer.
Les copies exactes ne comptent qu'une fois ; un fichier illisible est compté et nommé dans cache/illisibles.json.
"""
import base64, hashlib, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed

import numpy as np

SITE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SITE)
CACHE = os.path.join(SITE, 'cache')
SR, FFT, NB_BANDES = 22050, 2048, 16
BORNES = np.geomspace(40, 11000, NB_BANDES + 1)
SANS_FENETRE = 0x08000000 if os.name == 'nt' else 0
DUREE_MIN = 0.06      # en dessous, il ne reste qu'une ou deux trames d'un fichier tronqué


def cadence(duree):
    """Trames de spectre par seconde : 10, interpolées à l'écran (poids des paquets)."""
    return 10


def outil(nom):
    p = shutil.which(nom)
    if p:
        return p
    for d in (r'C:\Program Files\Video Thumbnails Maker\FFmpeg\x64', r'C:\ffmpeg\bin', r'C:\Program Files\ffmpeg\bin'):
        c = os.path.join(d, nom + '.exe')
        if os.path.isfile(c):
            return c
    raise SystemExit(f'{nom} introuvable')


FFMPEG = outil('ffmpeg')


def lire_json(nom, defaut):
    p = os.path.join(CACHE, nom)
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return defaut


def ecrire_json(nom, donnees):
    os.makedirs(CACHE, exist_ok=True)
    tmp = os.path.join(CACHE, nom + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(donnees, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, os.path.join(CACHE, nom))


def lister():
    res = []
    for d, sous, fichiers in os.walk(RACINE):
        sous[:] = sorted(s for s in sous if not s.startswith(('.', '_')) and s != 'pages')
        res += [os.path.relpath(os.path.join(d, f), RACINE).replace('\\', '/') for f in sorted(fichiers) if f.lower().endswith(('.mp3', '.mp4'))]
    return res


def cle(rel):
    st = os.stat(os.path.join(RACINE, rel))
    return f'{os.path.basename(rel)}|{st.st_size}|{int(st.st_mtime)}'


def sha(rel):
    h = hashlib.sha256()
    with open(os.path.join(RACINE, rel), 'rb') as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def recenser():
    """→ {id: {rel, sha, poids, noms}} ; noms = tous les noms connus du son, ceux des doublons retirés compris (cache/noms.json)."""
    vus, noms = lire_json('sha.json', {}), lire_json('noms.json', {})
    fichiers = lister()
    cles = {r: cle(r) for r in fichiers}
    neufs = [r for r in fichiers if cles[r] not in vus]
    with ThreadPoolExecutor(4) as ex:
        for r, h in zip(neufs, ex.map(sha, neufs)):
            vus[cles[r]] = h
    ecrire_json('sha.json', {k: vus[k] for k in set(cles.values())})
    res = {}
    for r in fichiers:
        h = vus[cles[r]]
        s = res.setdefault(h[:12], {'rel': r, 'sha': h, 'poids': os.path.getsize(os.path.join(RACINE, r)), 'noms': list(noms.get(h, [])), 'copies': 0})
        s['copies'] += 1
        n = os.path.splitext(os.path.basename(r))[0]
        if n not in s['noms']:
            s['noms'].append(n)
    return res


def decoder(rel):
    out = subprocess.run([FFMPEG, '-v', 'error', '-i', os.path.join(RACINE, rel), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, creationflags=SANS_FENETRE)
    return np.frombuffer(out.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def ondes(x, n):
    """RMS de n fenêtres, normalisé 0–1 (pics de l'onde)."""
    if len(x) < n:
        x = np.pad(x, (0, n - len(x)))
    k = len(x) // n
    r = np.sqrt(np.mean(x[:k * n].reshape(n, k) ** 2, axis=1))
    m = r.max()
    return [round(float(v), 2) for v in (r / m if m > 0 else r)]


def analyse(ident, rel):
    x = decoder(rel)
    duree = len(x) / SR
    if duree < DUREE_MIN:
        return ident, None
    if len(x) < FFT:
        x = np.pad(x, (0, FFT - len(x)))
    ips = cadence(duree)
    pas = SR // ips
    n = 1 + (len(x) - FFT) // pas
    fen = np.hanning(FFT).astype(np.float32)
    freqs = np.fft.rfftfreq(FFT, 1 / SR).astype(np.float32)
    coupes = np.searchsorted(freqs, BORNES)
    bandes = np.empty((n, NB_BANDES), np.float32)
    centroide, largeur, platitude = (np.empty(n, np.float32) for _ in range(3))
    for d in range(0, n, 1024):                      # par blocs : mémoire bornée
        bloc = x[np.arange(FFT)[None, :] + pas * np.arange(d, min(d + 1024, n))[:, None]] * fen
        p = (np.abs(np.fft.rfft(bloc, axis=1)) ** 2 + 1e-12).astype(np.float32)
        f = d + len(bloc)
        for b in range(NB_BANDES):
            bandes[d:f, b] = p[:, coupes[b]:max(coupes[b] + 1, coupes[b + 1])].sum(axis=1)
        s = p.sum(axis=1)
        c = (p * freqs).sum(axis=1) / s
        centroide[d:f] = c
        largeur[d:f] = np.sqrt((p * (freqs - c[:, None]) ** 2).sum(axis=1) / s)
        platitude[d:f] = np.exp(np.mean(np.log(p), axis=1)) / np.mean(p, axis=1)
    db = 10 * np.log10(bandes + 1e-12)
    bas, haut = np.percentile(db, 5), np.percentile(db, 99)
    spectre = np.clip((db - bas) / max(haut - bas, 1e-6) * 255, 0, 255).astype(np.uint8)
    env = np.array([np.sqrt(np.mean(x[i * pas:(i + 1) * pas] ** 2)) for i in range(n)])
    rms, crete = float(np.sqrt(np.mean(x ** 2)) + 1e-9), float(np.max(np.abs(x)) + 1e-9)
    poids = env / (env.sum() + 1e-9)                 # moyennes pondérées par l'énergie : le silence ne compte pas
    moy = (bandes * poids[:, None]).sum(axis=0)
    moy = moy / (moy.sum() + 1e-12)
    haut_env = env.max()
    with open(os.path.join(CACHE, 'spectres', ident + '.b64'), 'w', encoding='ascii') as f:
        f.write(base64.b64encode(spectre.tobytes()).decode('ascii'))
    return ident, {
        'duree': round(duree, 3), 'ips': ips, 'trames': n,
        'rms_db': round(20 * np.log10(rms), 2), 'crete_db': round(20 * np.log10(crete), 2),
        'centroide': round(float((centroide * poids).sum()), 1), 'largeur': round(float((largeur * poids).sum()), 1),
        'platitude': round(float((platitude * poids).sum()), 4),
        'attaque': round(float(np.argmax(env >= 0.9 * haut_env) / ips), 3) if haut_env > 0 else 0.0,
        'activite': round(float(np.mean(env > 0.1 * haut_env)), 3) if haut_env > 0 else 0.0,
        'bandes': [round(float(v), 4) for v in moy],
        'pics': ondes(x[:int(duree * SR)], 300 if duree >= 60 else 160),
        'mini': ondes(x[:int(duree * SR)], 32),       # profil court : cartes et recherche par dessin
    }


def main():
    t0 = time.time()
    os.makedirs(os.path.join(CACHE, 'spectres'), exist_ok=True)
    src = recenser()
    cache = {k: a for k, a in lire_json('analyses.json', {}).items() if a['duree'] >= DUREE_MIN}
    faire = [k for k in src if k not in cache or not os.path.isfile(os.path.join(CACHE, 'spectres', k + '.b64'))]
    ill = lire_json('illisibles.json', {})
    faire = sorted((k for k in faire if k not in ill), key=lambda k: -src[k]['poids'])   # les plus longs d'abord : cœurs occupés jusqu'au bout
    print(f'Recensement : {len(src)} sons distincts, {len(faire)} à analyser ({time.time() - t0:.0f} s)', flush=True)
    with ProcessPoolExecutor(4) as ex:
        fut = {ex.submit(analyse, k, src[k]['rel']): k for k in faire}
        for i, f in enumerate(as_completed(fut), 1):
            k = fut[f]
            try:
                _, a = f.result()
            except Exception as e:                   # un son illisible ne bloque pas les autres
                a = None
                print('  ERREUR', src[k]['rel'], repr(e)[:120], flush=True)
            if a:
                cache[k] = a
            else:
                ill[k] = src[k]['rel']
            if i % 1000 == 0:
                print(f'  {i}/{len(faire)} ({time.time() - t0:.0f} s)', flush=True)
                ecrire_json('analyses.json', cache)
    ecrire_json('illisibles.json', {k: {'rel': src[k]['rel'], 'copies': src[k]['copies']} for k in ill if k in src})
    ecrire_json('sources.json', {k: v for k, v in src.items() if k in cache})
    ecrire_json('analyses.json', {k: cache[k] for k in src if k in cache})
    tot = sum(cache[k]['duree'] for k in src if k in cache)
    print(f'Analyses : {sum(k in cache for k in src)} sons, {tot / 3600:.1f} h, {sum(src[k]['copies'] for k in ill if k in src)} fichier(s) abîmé(s), {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
