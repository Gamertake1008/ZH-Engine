"""Effekte von Mercers Einheiten: Zenit (Mündungsfeuer, Leuchtspur, Luftexplosion, abgeschossenes Flugzeug, Dampf) , Hornisse (Pulskanone, Plasmaraketen, Triebwerke)
Goliath (Aufladen, Doppelschuss der Schienenkanone, Einschlag, Dampf), Sonne (der Kern, der Strahl vom Himmel, der Brand am Boden)
und Hagel (Lichtwelle durch die Zellen, Magnetwurf, Zündung in der Luft, Leuchtspur, Sturz, Einschlag).
Alles mit farbe=True glüht in der Farbe des Spielers (PlayerColored, FXList.h und ParticleSys.cpp), der Rest ist echtes Feuer und Rauch.
Bilder JGM…: scripts/models/mercer/effekte.py. Zeiten in Bildern (30 je Sekunde), Wege in Spieleinheiten je Bild.
"""
import functools

N = 'JudgementMercer'
WEISS = (255, 255, 255)


def _z(w):
    a, b = w if isinstance(w, tuple) else (w, w)
    return f'{a:.2f} {b:.2f}'


def partikel(name, bild, farbe=False, shader='ADDITIVE', leben=10, system=1, groesse=10, wuchs=0, wuchsdaempfung=1.0, alpha=((1, 0), (0, 10)), farben=((WEISS, 0),), anzahl=1, pause=0, spaeter=0,
             tempo=None, kugel=0, zylinder=None, bremse=1.0, schwer=0, dreh=0, anfang=(0.0, 6.28), spur=None, stufe='WEAPON_EXPLOSION', trift=(0, 0, 0), wind='Unused', wer='Zenit'):
    """tempo: Zahl oder (von, bis) = nach allen Seiten, dreimal (von, bis) = entlang der Achsen (x = Schussrichtung). spur: hängt an jeden Partikel ein weiteres System."""
    z = [f'ParticleSystem {N}{wer}{name}', f'  Priority = {stufe}', '  IsOneShot = No', f'  Shader = {shader}', '  Type = PARTICLE', f'  ParticleName = {bild}.tga']
    if farbe:
        z.append('  PlayerColored = Yes')
    if spur:
        z.append(f'  PerParticleAttachedSystem = {N}{wer}{spur}')
    z += [f'  AngleZ = {_z(anfang)}', f'  AngularRateZ = {_z((-dreh, dreh))}', '  AngularDamping = 0.98 0.99', f'  VelocityDamping = {_z(bremse)}', f'  Gravity = {-schwer:.3f}',
          f'  Lifetime = {_z(leben)}', f'  SystemLifetime = {system}', f'  Size = {_z(groesse)}', '  StartSizeRate = 0.00 0.00', f'  SizeRate = {_z(wuchs)}',
          f'  SizeRateDamping = {_z(wuchsdaempfung)}']
    for i in range(8):
        w, b = alpha[i] if i < len(alpha) else (0, 0)
        z.append(f'  Alpha{i + 1} = {_z(w)} {b}')
    for i in range(8):
        (r, g, q), b = farben[i] if i < len(farben) else ((0, 0, 0), 0)
        z.append(f'  Color{i + 1} = R:{r} G:{g} B:{q} {b}')
    z += ['  ColorScale = 0.00 0.00', f'  BurstDelay = {_z(pause)}', f'  BurstCount = {_z(anzahl)}', f'  InitialDelay = {_z(spaeter)}', '  DriftVelocity = X:{:.2f} Y:{:.2f} Z:{:.2f}'.format(*trift)]
    if isinstance(tempo, tuple) and isinstance(tempo[0], tuple):
        z += ['  VelocityType = ORTHO', *(f'  VelOrtho{a} = {_z(t)}' for a, t in zip('XYZ', tempo))]
    elif tempo:
        z += ['  VelocityType = SPHERICAL', f'  VelSpherical = {_z(tempo)}']
    else:
        z += ['  VelocityType = ORTHO', '  VelOrthoX = 0.00 0.00', '  VelOrthoY = 0.00 0.00', '  VelOrthoZ = 0.00 0.00']
    if kugel:
        z += ['  VolumeType = SPHERE', f'  VolSphereRadius = {kugel:.2f}']
    elif zylinder:
        z += ['  VolumeType = CYLINDER', f'  VolCylinderRadius = {zylinder[0]:.2f}', f'  VolCylinderLength = {zylinder[1]:.2f}']
    else:
        z += ['  VolumeType = POINT']
    z += ['  IsHollow = No', '  IsGroundAligned = No', '  IsEmitAboveGroundOnly = No', '  IsParticleUpTowardsEmitter = No', f'  WindMotion = {wind}', 'End']
    return '\n'.join(z) + '\n\n'


FEUER = (((255, 236, 190), 0), ((255, 150, 45), 7), ((190, 62, 12), 16), ((60, 16, 4), 26))


def partikelsysteme():
    p = partikel
    return (
        # ---- Schuss: heller Stern, Feuerzunge, Funken nach vorn, Pulverrauch zur Seite, ausgeworfene Hülse
        p('Stern', 'JGMStern', True, leben=(5, 7), groesse=(58, 74), wuchs=3, alpha=((1, 0), (0.9, 2), (0, 7)))
        + p('Kern', 'JGMBlende', leben=(4, 5), groesse=(38, 46), alpha=((1, 0), (0.8, 2), (0, 5)))
        + p('Flamme', 'JGMKugel', leben=(5, 8), groesse=(9, 13), wuchs=1.1, alpha=((1, 0), (0.8, 3), (0, 8)), farben=(((255, 240, 205), 0), ((255, 160, 60), 3), ((190, 60, 15), 8)), anzahl=6, tempo=((0.4, 4.5), (-0.7, 0.7), (-0.7, 0.7)), bremse=0.80, dreh=0.2)
        + p('Zunge', 'JGMKugel', True, leben=(5, 8), groesse=(12, 17), wuchs=1.6, alpha=((0.8, 0), (0.5, 3), (0, 8)), anzahl=7, tempo=((1, 6.5), (-0.9, 0.9), (-0.9, 0.9)), bremse=0.80, dreh=0.2)
        + p('Funken', 'EXFuzzyDot', True, leben=(8, 16), groesse=(1.0, 2.2), alpha=((1, 0), (0.9, 6), (0, 16)), anzahl=(10, 16), tempo=((3, 11), (-1.9, 1.9), (-1.9, 1.9)), bremse=0.90, schwer=0.05)
        + p('Pulver', 'EXSmokePuff', shader='ALPHA', leben=(26, 42), groesse=(7, 11), wuchs=1.0, wuchsdaempfung=0.95, alpha=((0.0, 0), (0.42, 3), (0.24, 16), (0, 42)),
            farben=(((150, 146, 142), 0), ((105, 103, 102), 20)), anzahl=(3, 4), tempo=((0.2, 1.6), (-1.7, 1.7), (-0.8, 1.2)), bremse=0.90, dreh=0.05, trift=(0, 0, 0.12))
        + p('Huelse', 'EXShell', leben=(34, 44), groesse=(4.2, 5.0), alpha=((1, 0), (1, 30), (0, 44)), farben=(((255, 196, 104), 0), ((150, 84, 30), 24)), tempo=((-0.7, 0.2), (-1.3, 1.3), (1.0, 1.9)),
            schwer=0.14, dreh=0.5, spur='Huelsenrauch')
        + p('Huelsenrauch', 'EXSmokePuff', shader='ALPHA', leben=(8, 14), system=16, groesse=(1.4, 2.0), wuchs=0.22, alpha=((0.26, 0), (0, 14)), farben=(((170, 168, 165), 0),), pause=2)
        # ---- Leuchtspur der Granate (fliegt etwa 25 Einheiten je Bild: viele Punkte auf einmal, die Engine verteilt sie auf den Weg)
        + p('Spur', 'EXFuzzyDot', True, leben=(8, 13), system=0, groesse=(3.0, 4.2), wuchs=-0.14, alpha=((0.62, 0), (0.30, 5), (0, 13)), anzahl=10, stufe='WEAPON_TRAIL')
        + p('Spurrauch', 'EXSmokePuff', shader='ALPHA', leben=(24, 36), system=0, groesse=(2.4, 3.4), wuchs=0.16, alpha=((0.10, 0), (0.14, 4), (0, 36)), farben=(((165, 165, 170), 0),), anzahl=5, stufe='WEAPON_TRAIL')
        # ---- Luftexplosion: Blitz, Feuerball, Druckwelle, Entladung, Splitter mit Schweif, Nachknistern, stehende Flakwolke
        + p('Blitz', 'JGMStern', True, leben=(3, 4), groesse=(52, 66), wuchs=7, alpha=((1, 0), (0.8, 1), (0, 4)))
        # wie eine Blendgranate: greller weißer Kern, zuckt zweimal nach, dazu ein weiter Schein, der den Himmel erhellt
        + p('Weiss', 'JGMBlende', leben=(5, 6), groesse=(78, 92), wuchs=-4, alpha=((1, 0), (1, 2), (0, 6)))
        + p('Nachblitz', 'JGMBlende', leben=(2, 3), system=3, groesse=(44, 64), alpha=((1, 0), (0, 3)), spaeter=(6, 9), pause=(3, 4), kugel=6)
        + p('Schein', 'JGMBlende', True, leben=(12, 15), groesse=(190, 230), wuchs=4, alpha=((0.62, 0), (0.34, 4), (0, 15)))
        + p('Ball', 'JGMKugel', leben=(12, 20), groesse=(9, 15), wuchs=1.7, wuchsdaempfung=0.86, alpha=((0.95, 0), (0.75, 6), (0, 20)), farben=FEUER, anzahl=(4, 5), tempo=(0.2, 1.1), kugel=3.5, dreh=0.06)
        + p('Welle', 'JGMRing', True, leben=(11, 13), groesse=(10, 14), wuchs=7.4, wuchsdaempfung=0.93, alpha=((0.95, 0), (0.55, 5), (0, 13)))
        + p('Entladung', 'JGMBlitze', True, leben=(3, 5), system=9, groesse=(34, 58), wuchs=2, alpha=((1, 0), (0.25, 2), (0.9, 3), (0, 5)), pause=(1, 2), kugel=5)
        + p('Splitter', 'EXFuzzyDot', True, leben=(17, 30), groesse=(1.4, 2.6), alpha=((1, 0), (1, 14), (0, 30)), anzahl=(16, 22), tempo=(2.0, 5.2), bremse=0.95, schwer=0.055)
        + p('Schweife', 'EXFuzzyDot', True, leben=(18, 27), groesse=(3.0, 4.0), alpha=((1, 0), (1, 16), (0, 27)), anzahl=(6, 8), tempo=(2.6, 4.4), bremse=0.955, schwer=0.07, spur='Schweif')
        + p('Schweif', 'EXFuzzyDot', True, leben=(8, 12), system=24, groesse=(2.0, 2.8), wuchs=-0.14, alpha=((0.7, 0), (0, 12)), anzahl=2)
        + p('Knistern', 'JGMFunken', True, leben=(4, 6), system=16, groesse=(9, 20), wuchs=1.2, alpha=((1, 0), (0, 6)), pause=(1, 2), spaeter=(3, 5), kugel=24)
        + p('Wolke', 'EXSmokePuf07', shader='ALPHA', leben=(75, 120), groesse=(9, 14), wuchs=0.95, wuchsdaempfung=0.955, alpha=((0, 0), (0.62, 5), (0.40, 45), (0, 120)),
            farben=(((120, 100, 86), 0), ((46, 44, 44), 14), ((74, 73, 74), 90)), anzahl=(3, 4), tempo=(0.15, 0.6), kugel=5, bremse=0.94, dreh=0.02, trift=(0.03, 0.02, 0.04), wind='PingPong')
        + p('Nachglut', 'EXFuzzyDot', True, leben=(34, 48), groesse=(26, 32), wuchs=0.3, alpha=((0.46, 0), (0.20, 16), (0, 48)))
        # ---- Abgeschossenes Flugzeug: Feuerball, brennende Trümmer mit Rauchfahnen, doppelte Druckwelle
        + p('TodBall', 'JGMKugel', leben=(22, 38), system=5, groesse=(18, 28), wuchs=2.3, wuchsdaempfung=0.90, alpha=((1, 0), (0.8, 12), (0, 38)), farben=((FEUER[0][0], 0), (FEUER[1][0], 12), (FEUER[2][0], 26), (FEUER[3][0], 38)),
            anzahl=(3, 4), tempo=(0.4, 1.9), kugel=8, bremse=0.94, dreh=0.05)
        + p('TodWelle', 'JGMRing', True, leben=(18, 21), system=7, groesse=(16, 22), wuchs=11, wuchsdaempfung=0.94, alpha=((1, 0), (0.6, 8), (0, 21)), pause=5)
        + p('TodTeile', 'JGMKugel', leben=(48, 80), groesse=(3.4, 6.0), wuchs=-0.03, alpha=((1, 0), (0.9, 50), (0, 80)), farben=(((255, 214, 140), 0), ((255, 128, 36), 30), ((170, 50, 10), 70)), anzahl=(9, 12), tempo=(1.6, 3.9),
            bremse=0.975, schwer=0.095, dreh=0.3, spur='TodFahne')
        + p('TodFahne', 'EXSmokePuf07', shader='ALPHA', leben=(20, 44), system=66, groesse=(2.2, 4.4), wuchs=(0.16, 0.36), wuchsdaempfung=0.985, alpha=((0.0, 0), (0.30, 3), (0.15, 18), (0, 44)),
            farben=(((255, 150, 60), 0), ((112, 92, 80), 5), ((84, 80, 78), 24)), tempo=(0.05, 0.28), dreh=0.05, trift=(0.03, 0.02, 0.04))
        + p('TodRauch', 'EXSmokePuf07', shader='ALPHA', leben=(90, 150), system=8, groesse=(16, 24), wuchs=1.2, wuchsdaempfung=0.965, alpha=((0, 0), (0.52, 8), (0.32, 60), (0, 150)),
            farben=(((130, 92, 62), 0), ((38, 36, 36), 18), ((66, 65, 66), 110)), anzahl=2, tempo=(0.3, 1.1), kugel=9, bremse=0.95, dreh=0.02, trift=(0, 0, 0.06), wind='PingPong')
        # ---- Heiße Rohre: leichter Dampf beim Dauerfeuer, kräftiger in der Ladepause
        + p('Dampf', 'EXSmokePuff', shader='ALPHA', leben=(22, 34), system=0, groesse=(1.8, 2.8), wuchs=0.24, alpha=((0, 0), (0.20, 4), (0, 34)), farben=(((225, 225, 228), 0),), pause=2, tempo=((-0.15, 0.15), (-0.15, 0.15), (0.2, 0.5)),
            dreh=0.04, trift=(0, 0, 0.16), stufe='CONSTANT')
        + p('DampfStark', 'EXSmokePuff', shader='ALPHA', leben=(28, 46), system=0, groesse=(2.4, 4.0), wuchs=0.40, alpha=((0, 0), (0.40, 4), (0.18, 22), (0, 46)), farben=(((238, 238, 240), 0),), anzahl=2, pause=1,
            tempo=((-0.35, 0.35), (-0.35, 0.35), (0.3, 0.9)), dreh=0.05, trift=(0, 0, 0.20), stufe='CONSTANT'))


def _liste(name, *stuecke, wer='Zenit'):
    aus = f'FXList {N}{wer}{name}\n'
    for s in stuecke:
        if isinstance(s, str):
            s = ('ParticleSystem', dict(Name=N + wer + s))
        aus += f'  {s[0]}\n' + ''.join(f'    {k} = {v}\n' for k, v in s[1].items()) + '  End\n'
    return aus + 'End\n\n'


def hornisse_partikel():
    p = functools.partial(partikel, wer='Hornisse')
    return (
        # ---- Pulskanone: kleiner Stern, Funken nach vorn; am Ziel ein Spritzer aus Licht
        p('Stern', 'JGMStern', True, leben=(3, 4), groesse=(17, 24), wuchs=1.5, alpha=((1, 0), (0, 4)))
        + p('Kern', 'JGMBlende', leben=(2, 3), groesse=(9, 12), alpha=((1, 0), (0, 3)))
        + p('Zunge', 'JGMKugel', True, leben=(3, 5), groesse=(3.4, 5), wuchs=0.5, alpha=((0.9, 0), (0, 5)), anzahl=3, tempo=((1, 4.5), (-0.4, 0.4), (-0.4, 0.4)), bremse=0.82, dreh=0.2)
        + p('Einschlag', 'JGMStern', True, leben=(4, 6), groesse=(15, 23), wuchs=1.2, alpha=((1, 0), (0.6, 2), (0, 6)))
        + p('Spritzer', 'EXFuzzyDot', True, leben=(8, 15), groesse=(0.9, 1.7), alpha=((1, 0), (0.9, 7), (0, 15)), anzahl=(6, 9), tempo=((-1.5, 1.5), (-1.5, 1.5), (0.6, 2.8)), bremse=0.95, schwer=0.13)
        + p('Staub', 'EXSmokePuff', shader='ALPHA', leben=(18, 30), groesse=(4, 6), wuchs=0.5, wuchsdaempfung=0.94, alpha=((0, 0), (0.32, 3), (0, 30)), farben=(((122, 112, 98), 0),), tempo=((-0.3, 0.3), (-0.3, 0.3), (0.2, 0.8)), dreh=0.05)
        # ---- Rakete: Startblitz, Rückstoß nach hinten, dichte Leuchtspur mit feinem Rauch
        + p('Startblitz', 'JGMStern', True, leben=(4, 6), groesse=(30, 42), wuchs=2, alpha=((1, 0), (0.7, 2), (0, 6)))
        + p('Startrauch', 'EXSmokePuff', shader='ALPHA', leben=(24, 40), groesse=(5, 8), wuchs=0.8, wuchsdaempfung=0.95, alpha=((0, 0), (0.42, 3), (0.2, 18), (0, 40)), farben=(((176, 174, 178), 0), ((120, 119, 122), 20)), anzahl=(3, 4),
            tempo=((-2.4, -0.4), (-0.7, 0.7), (-0.5, 0.6)), bremse=0.90, dreh=0.05)
        + p('Spur', 'EXFuzzyDot', True, leben=(12, 19), system=0, groesse=(2.3, 3.0), wuchs=-0.10, alpha=((0.80, 0), (0.45, 7), (0, 19)), anzahl=7, stufe='WEAPON_TRAIL')
        + p('Glut', 'JGMBlende', True, leben=(2, 3), system=0, groesse=(13, 18), alpha=((0.8, 0), (0, 3)), stufe='WEAPON_TRAIL')
        + p('Abgas', 'EXFuzzyDot', True, leben=(5, 8), system=0, groesse=(1.8, 2.6), wuchs=-0.14, alpha=((0.26, 0), (0, 8)), pause=1, tempo=((-0.7, -0.3), (-0.08, 0.08), (-0.05, 0.12)), stufe='CONSTANT')
        # ---- Plasma-Einschlag: greller Blitz, Kuppel aus Licht, Druckwelle am Boden, Entladungen, Funkenregen, Rauch
        + p('Blitz', 'JGMStern', True, leben=(4, 5), groesse=(62, 80), wuchs=6, alpha=((1, 0), (0.8, 2), (0, 5)))
        + p('Weiss', 'JGMBlende', leben=(4, 5), groesse=(40, 50), wuchs=-2, alpha=((1, 0), (0, 5)))
        + p('Schein', 'JGMBlende', True, leben=(12, 16), groesse=(72, 90), wuchs=2, alpha=((0.45, 0), (0.24, 6), (0, 16)))
        + p('Plasma', 'JGMKugel', True, leben=(10, 17), groesse=(10, 15), wuchs=1.5, wuchsdaempfung=0.88, alpha=((0.9, 0), (0.6, 6), (0, 17)), anzahl=(5, 6), tempo=((-0.9, 0.9), (-0.9, 0.9), (0.2, 1.3)), kugel=3, bremse=0.92, dreh=0.1)
        + p('Feuer', 'JGMKugel', leben=(12, 20), groesse=(7, 11), wuchs=1.2, wuchsdaempfung=0.88, alpha=((0.9, 0), (0.6, 8), (0, 20)), farben=FEUER, anzahl=(2, 3), tempo=((-0.5, 0.5), (-0.5, 0.5), (0.5, 1.5)), kugel=3, dreh=0.06)
        + p('Welle', 'JGMRing', True, leben=(10, 12), groesse=(8, 11), wuchs=5.4, wuchsdaempfung=0.92, alpha=((0.9, 0), (0.5, 5), (0, 12)))
        + p('Entladung', 'JGMBlitze', True, leben=(3, 5), system=12, groesse=(24, 42), wuchs=1.4, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 3), kugel=6)
        + p('Funken', 'EXFuzzyDot', True, leben=(18, 34), groesse=(1.3, 2.4), alpha=((1, 0), (1, 18), (0, 34)), anzahl=(14, 20), tempo=((-2.4, 2.4), (-2.4, 2.4), (1.0, 4.4)), bremse=0.96, schwer=0.14)
        + p('Rauch', 'EXSmokePuf07', shader='ALPHA', leben=(50, 85), groesse=(8, 12), wuchs=0.8, wuchsdaempfung=0.96, alpha=((0, 0), (0.46, 6), (0.26, 40), (0, 85)), farben=(((104, 92, 88), 0), ((44, 42, 44), 14), ((72, 71, 74), 60)),
            anzahl=(2, 3), tempo=((-0.3, 0.3), (-0.3, 0.3), (0.3, 0.9)), kugel=3, bremse=0.95, dreh=0.02, trift=(0, 0, 0.08), wind='PingPong'))


def goliath_partikel():
    p = functools.partial(partikel, wer='Goliath')
    return (
        # ---- Ruhe: ab und zu springt ein Funke zwischen den Schienen über
        p('Ruhe', 'JGMBlitze', True, leben=(2, 4), system=0, groesse=(5, 9), alpha=((0.8, 0), (0, 4)), pause=(45, 110), spaeter=(0, 60), stufe='CONSTANT')
        # ---- Aufladen (eine Sekunde): Entladungen laufen über die Schienen, an der Mündung wächst eine Kugel aus Licht und saugt Funken an, die Speicher am Heck blitzen
        + p('Laden', 'JGMBlitze', True, leben=(2, 4), system=0, groesse=(11, 21), wuchs=1, alpha=((1, 0), (0.3, 2), (0, 4)), pause=(1, 2), kugel=9)
        + p('Kugel', 'JGMBlende', True, leben=(30, 31), system=2, groesse=(2, 3), wuchs=0.85, alpha=((0.2, 0), (0.7, 12), (1, 28), (0, 31)), pause=5)
        + p('Sog', 'EXFuzzyDot', True, leben=(7, 12), system=0, groesse=(1.0, 1.9), alpha=((0, 0), (1, 5), (0, 12)), anzahl=2, tempo=((-1.6, 0.4), (-0.9, 0.9), (-0.9, 0.9)), kugel=8, bremse=0.86)
        + p('Speicher', 'JGMBlitze', True, leben=(2, 4), system=0, groesse=(10, 18), alpha=((1, 0), (0, 4)), pause=(2, 4), kugel=4)
        # ---- Schuss: Lichtstern, zwei Druckwellen, lange Zunge, Funkenstrahl, Entladungen, aufgewirbelter Staub
        + p('Stern', 'JGMStern', True, leben=(6, 8), groesse=(96, 122), wuchs=4, alpha=((1, 0), (0.9, 2), (0, 8)))
        + p('Kern', 'JGMBlende', leben=(4, 6), groesse=(52, 64), wuchs=-3, alpha=((1, 0), (0.8, 2), (0, 6)))
        + p('Schein', 'JGMBlende', True, leben=(10, 13), groesse=(120, 150), wuchs=2, alpha=((0.45, 0), (0.22, 5), (0, 13)))
        + p('Zunge', 'JGMKugel', True, leben=(6, 11), groesse=(11, 17), wuchs=1.5, wuchsdaempfung=0.93, alpha=((0.9, 0), (0.55, 4), (0, 11)), anzahl=12, tempo=((1, 9.5), (-0.8, 0.8), (-0.8, 0.8)), bremse=0.82, dreh=0.2)
        + p('Funken', 'EXFuzzyDot', True, leben=(12, 26), groesse=(1.2, 2.6), alpha=((1, 0), (0.9, 12), (0, 26)), anzahl=(20, 28), tempo=((3, 13), (-2.2, 2.2), (-1.6, 2.6)), bremse=0.91, schwer=0.08)
        + p('Welle', 'JGMRing', True, leben=(10, 12), system=5, groesse=(9, 13), wuchs=6.5, wuchsdaempfung=0.93, alpha=((0.9, 0), (0.5, 5), (0, 12)), pause=4)
        + p('Entladung', 'JGMBlitze', True, leben=(3, 5), system=10, groesse=(26, 46), wuchs=1.5, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 3), kugel=5)
        + p('Qualm', 'EXSmokePuff', shader='ALPHA', leben=(30, 50), groesse=(8, 13), wuchs=1.0, wuchsdaempfung=0.95, alpha=((0, 0), (0.36, 4), (0.18, 22), (0, 50)), farben=(((176, 174, 180), 0), ((112, 111, 115), 24)), anzahl=(4, 5),
            tempo=((-0.6, 2.4), (-1.7, 1.7), (-0.5, 1.0)), bremse=0.90, dreh=0.05, trift=(0, 0, 0.10))
        + p('Staub', 'EXSmokePuff', shader='ALPHA', leben=(34, 58), groesse=(9, 14), wuchs=1.1, wuchsdaempfung=0.95, alpha=((0, 0), (0.34, 5), (0.18, 26), (0, 58)), farben=(((226, 202, 164), 0), ((206, 186, 154), 30)), anzahl=(9, 12),
            tempo=((-2.6, 2.6), (-2.6, 2.6), (0.05, 0.6)), bremse=0.90, dreh=0.04, trift=(0, 0, 0.05))
        # ---- Einschlag: greller Blitz, Plasma und Feuer, zwei Druckwellen, Entladungen, glühende Brocken mit Rauchfahnen, Funkenregen, Qualm
        + p('Blitz', 'JGMStern', True, leben=(5, 6), groesse=(92, 118), wuchs=7, alpha=((1, 0), (0.8, 2), (0, 6)))
        + p('Weiss', 'JGMBlende', leben=(5, 6), groesse=(60, 74), wuchs=-3, alpha=((1, 0), (1, 2), (0, 6)))
        + p('Plasma', 'JGMKugel', True, leben=(12, 21), groesse=(13, 19), wuchs=1.8, wuchsdaempfung=0.88, alpha=((0.9, 0), (0.6, 8), (0, 21)), anzahl=(6, 8), tempo=((-1.3, 1.3), (-1.3, 1.3), (0.2, 1.8)), kugel=4, bremse=0.92, dreh=0.1)
        + p('Glut', 'JGMKugel', leben=(16, 27), groesse=(9, 15), wuchs=1.5, wuchsdaempfung=0.89, alpha=((0.95, 0), (0.7, 10), (0, 27)), farben=FEUER, anzahl=(4, 5), tempo=((-0.8, 0.8), (-0.8, 0.8), (0.5, 1.9)), kugel=4, dreh=0.06)
        + p('Stoss', 'JGMRing', True, leben=(13, 15), system=6, groesse=(10, 14), wuchs=7.2, wuchsdaempfung=0.93, alpha=((1, 0), (0.6, 6), (0, 15)), pause=5)
        + p('Bogen', 'JGMBlitze', True, leben=(3, 5), system=20, groesse=(28, 52), wuchs=1.4, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 3), kugel=9)
        + p('Brocken', 'JGMKugel', leben=(30, 52), groesse=(2.2, 4.2), wuchs=-0.03, alpha=((1, 0), (0.9, 32), (0, 52)), farben=(((255, 220, 150), 0), ((255, 130, 40), 18), ((160, 46, 10), 46)), anzahl=(6, 9),
            tempo=((-2.6, 2.6), (-2.6, 2.6), (1.4, 4.4)), bremse=0.975, schwer=0.15, dreh=0.3, spur='Fahne')
        + p('Fahne', 'EXSmokePuf07', shader='ALPHA', leben=(16, 32), system=44, groesse=(1.8, 3.4), wuchs=(0.14, 0.30), wuchsdaempfung=0.985, alpha=((0, 0), (0.30, 3), (0.14, 14), (0, 32)),
            farben=(((255, 150, 60), 0), ((104, 90, 80), 5), ((80, 77, 76), 20)), tempo=(0.05, 0.25), dreh=0.05)
        + p('Regen', 'EXFuzzyDot', True, leben=(20, 40), groesse=(1.4, 2.8), alpha=((1, 0), (1, 22), (0, 40)), anzahl=(22, 30), tempo=((-3.4, 3.4), (-3.4, 3.4), (1.2, 5.6)), bremse=0.96, schwer=0.15)
        + p('Rauch', 'EXSmokePuf07', shader='ALPHA', leben=(70, 115), system=6, groesse=(11, 17), wuchs=0.95, wuchsdaempfung=0.965, alpha=((0, 0), (0.50, 8), (0.28, 50), (0, 115)),
            farben=(((112, 92, 80), 0), ((40, 38, 39), 16), ((70, 69, 71), 80)), anzahl=2, pause=2, tempo=((-0.4, 0.4), (-0.4, 0.4), (0.4, 1.2)), kugel=5, bremse=0.95, dreh=0.02, trift=(0, 0, 0.08), wind='PingPong')
        # ---- Danach dampfen die Spulen
        + p('Dampf', 'EXSmokePuff', shader='ALPHA', leben=(26, 44), system=70, groesse=(1.8, 3.2), wuchs=0.34, alpha=((0, 0), (0.30, 4), (0.14, 22), (0, 44)), farben=(((236, 236, 240), 0),), pause=(2, 4),
            tempo=((-0.25, 0.25), (-0.25, 0.25), (0.25, 0.7)), dreh=0.05, trift=(0, 0, 0.18), stufe='CONSTANT'))


def sonne_partikel():
    p = functools.partial(partikel, wer='Sonne')
    kern = dict(system=0, stufe='CONSTANT')
    return (
        # ---- Der Kern in Ruhe: weicher Schein, kleine Flammen auf der Oberfläche, ab und zu ein Bogen
        p('Schein', 'JGMBlende', True, leben=(8, 11), groesse=(17, 21), wuchs=0.2, alpha=((0, 0), (0.42, 4), (0, 11)), pause=(3, 4), **kern)
        + p('Korona', 'JGMKugel', True, leben=(9, 16), groesse=(2.4, 4.2), wuchs=0.10, alpha=((0, 0), (0.7, 4), (0, 16)), pause=(1, 2), tempo=(0.10, 0.28), kugel=2.2, dreh=0.1, **kern)
        + p('Bogen', 'JGMBlitze', True, leben=(2, 4), groesse=(6, 12), alpha=((1, 0), (0, 4)), pause=(9, 26), kugel=2.4, **kern)
        + p('Weiss', 'JGMBlende', leben=(5, 7), groesse=(7.5, 9), alpha=((0, 0), (0.7, 2), (0, 7)), pause=(2, 3), **kern)                                     # weiß glühende Mitte
        # ---- Laden (anderthalb Sekunden): Licht strömt hinein, der Kern schwillt an
        + p('Wachsen', 'JGMBlende', True, leben=(44, 46), groesse=(8, 10), wuchs=0.85, alpha=((0.1, 0), (0.6, 24), (1, 42), (0, 46)), pause=100, **kern)
        + p('Sog', 'EXFuzzyDot', True, leben=(8, 14), groesse=(1.0, 2.0), alpha=((0, 0), (1, 6), (0, 14)), anzahl=2, tempo=((-0.6, 0.6), (-0.6, 0.6), (-0.1, 1.3)), kugel=11, bremse=0.92, **kern)
        # ---- Der Strahl steht: großer Lichthof, Flammen lodern rundum, dichte Bögen
        + p('Glanz', 'JGMBlende', True, leben=(6, 9), groesse=(38, 48), wuchs=0.5, alpha=((0, 0), (0.55, 3), (0, 9)), pause=(2, 3), **kern)
        + p('Flammen', 'JGMKugel', True, leben=(10, 20), groesse=(4, 7), wuchs=0.22, alpha=((0, 0), (0.85, 4), (0, 20)), anzahl=2, tempo=(0.2, 0.55), kugel=3.4, dreh=0.14, trift=(0, 0, 0.12), **kern)
        + p('Glut', 'JGMBlende', leben=(4, 6), groesse=(17, 21), alpha=((0, 0), (0.9, 2), (0, 6)), pause=(1, 2), **kern)
        + p('Bogengross', 'JGMBlitze', True, leben=(2, 4), groesse=(13, 26), wuchs=0.8, alpha=((1, 0), (0.3, 2), (0, 4)), pause=(1, 3), kugel=5, **kern)
        # ---- Am Fuß des Strahls hinauf: Ringe steigen, Funken werden mitgerissen
        + p('Aufring', 'JGMRing', True, leben=(12, 15), groesse=(9, 12), wuchs=1.2, alpha=((0.7, 0), (0.4, 7), (0, 15)), tempo=((0, 0), (0, 0), (2.4, 3.2)))
        + p('Auffunken', 'EXFuzzyDot', True, leben=(18, 34), groesse=(1.0, 2.2), alpha=((1, 0), (0.8, 18), (0, 34)), anzahl=(4, 6), tempo=((-0.35, 0.35), (-0.35, 0.35), (2.0, 6.0)), kugel=4, bremse=0.98)
        # ---- Einschlag: Blitz, drei Druckwellen, Erde und Glut spritzen
        + p('Blitz', 'JGMStern', True, leben=(8, 10), groesse=(150, 185), wuchs=7, alpha=((1, 0), (0.8, 3), (0, 10)))
        + p('Blitzkern', 'JGMBlende', leben=(7, 9), groesse=(80, 100), wuchs=-3, alpha=((1, 0), (1, 3), (0, 9)))
        + p('Hof', 'JGMBlende', True, leben=(16, 20), groesse=(170, 210), wuchs=2, alpha=((0.55, 0), (0.3, 8), (0, 20)))
        + p('Stoss', 'JGMRing', True, leben=(18, 21), system=12, groesse=(12, 18), wuchs=9, wuchsdaempfung=0.94, alpha=((1, 0), (0.6, 8), (0, 21)), pause=5)
        + p('Brocken', 'JGMKugel', leben=(34, 60), groesse=(2.4, 4.8), wuchs=-0.03, alpha=((1, 0), (0.9, 36), (0, 60)), farben=(((255, 220, 150), 0), ((255, 130, 40), 18), ((160, 46, 10), 50)), anzahl=(12, 16),
            tempo=((-3.4, 3.4), (-3.4, 3.4), (1.8, 5.6)), bremse=0.975, schwer=0.15, dreh=0.3, spur='Fahne')
        + p('Fahne', 'EXSmokePuf07', shader='ALPHA', leben=(18, 36), system=50, groesse=(2.0, 3.8), wuchs=(0.16, 0.34), wuchsdaempfung=0.985, alpha=((0, 0), (0.30, 3), (0.14, 16), (0, 36)),
            farben=(((255, 150, 60), 0), ((104, 90, 80), 5), ((80, 77, 76), 22)), tempo=(0.05, 0.25), dreh=0.05)
        + p('Staub', 'EXSmokePuff', shader='ALPHA', leben=(50, 80), groesse=(14, 22), wuchs=1.5, wuchsdaempfung=0.95, alpha=((0, 0), (0.42, 6), (0.2, 36), (0, 80)), farben=(((226, 202, 164), 0), ((206, 186, 154), 40)), anzahl=(16, 20),
            tempo=((-4.2, 4.2), (-4.2, 4.2), (0.1, 0.8)), bremse=0.91, dreh=0.04, trift=(0, 0, 0.05))
        # ---- Der Brand unter dem Strahl, fünfmal je Sekunde; heiß kommt mehr dazu
        + p('Fuss', 'JGMBlende', True, leben=(8, 10), groesse=(58, 72), wuchs=0.6, alpha=((0, 0), (0.6, 3), (0, 10)))
        + p('Mitte', 'JGMBlende', leben=(8, 10), groesse=(22, 30), alpha=((0, 0), (0.8, 3), (0, 10)))
        + p('Lohe', 'JGMKugel', True, leben=(12, 22), groesse=(8, 13), wuchs=0.7, wuchsdaempfung=0.94, alpha=((0, 0), (0.8, 4), (0, 22)), anzahl=(3, 4), tempo=((-0.7, 0.7), (-0.7, 0.7), (0.5, 1.9)), kugel=7, dreh=0.1)
        + p('Feuer', 'JGMKugel', leben=(16, 28), groesse=(8, 13), wuchs=0.8, wuchsdaempfung=0.93, alpha=((0.9, 0), (0.7, 10), (0, 28)), farben=FEUER, anzahl=(2, 3), tempo=((-1.0, 1.0), (-1.0, 1.0), (0.4, 1.6)), kugel=9, dreh=0.08)
        + p('Spritzer', 'EXFuzzyDot', True, leben=(16, 32), groesse=(1.2, 2.6), alpha=((1, 0), (1, 18), (0, 32)), anzahl=(8, 12), tempo=((-2.8, 2.8), (-2.8, 2.8), (1.4, 5.0)), kugel=5, bremse=0.96, schwer=0.15)
        + p('Rauch', 'EXSmokePuf07', shader='ALPHA', leben=(70, 110), groesse=(12, 18), wuchs=0.8, wuchsdaempfung=0.97, alpha=((0, 0), (0.42, 10), (0.24, 50), (0, 110)),
            farben=(((112, 92, 80), 0), ((44, 42, 43), 16), ((78, 77, 79), 80)), anzahl=1, tempo=((-0.9, 0.9), (-0.9, 0.9), (0.6, 1.4)), kugel=12, bremse=0.97, dreh=0.02, trift=(0, 0, 0.10), wind='PingPong')
        + p('Ring', 'JGMRing', True, leben=(13, 16), groesse=(16, 22), wuchs=5, wuchsdaempfung=0.94, alpha=((0.8, 0), (0.45, 7), (0, 16)))
        + p('Entladung', 'JGMBlitze', True, leben=(3, 5), system=6, groesse=(34, 60), wuchs=1.4, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 3), kugel=11)
        + p('Schmelze', 'JGMKugel', leben=(24, 44), groesse=(1.8, 3.4), wuchs=-0.03, alpha=((1, 0), (0.9, 26), (0, 44)), farben=(((255, 236, 190), 0), ((255, 150, 50), 16), ((170, 50, 10), 40)), anzahl=(3, 5),
            tempo=((-2.0, 2.0), (-2.0, 2.0), (1.6, 4.4)), kugel=6, bremse=0.98, schwer=0.15, dreh=0.3))


def hagel_partikel():
    """24 Raketen auf einmal: Jeder Effekt ist klein und kurz, erst alle zusammen machen das Bild."""
    p = functools.partial(partikel, wer='Hagel')
    steht = dict(system=0, stufe='CONSTANT')
    return (
        # ---- Schwebekissen; aufgeklappt springen Funken zwischen den Zellen über; beim Zielen läuft die Lichtwelle durch den Block
        p('Kissen', 'JGMBlende', True, leben=(8, 11), groesse=(15, 19), alpha=((0, 0), (0.30, 4), (0, 11)), pause=(3, 4), trift=(0, 0, -0.10), **steht)
        + p('Ruhe', 'JGMBlitze', True, leben=(2, 4), groesse=(5, 10), alpha=((0.8, 0), (0, 4)), pause=(14, 40), kugel=9, **steht)
        + p('Bogen', 'JGMBlitze', True, leben=(2, 4), groesse=(9, 19), wuchs=0.6, alpha=((1, 0), (0.3, 2), (0, 4)), anzahl=2, pause=(1, 2), kugel=13, **steht)
        + p('Auge', 'JGMStern', True, leben=(3, 5), groesse=(13, 19), alpha=((0.9, 0), (0, 5)), pause=(1, 3), **steht)
        + ''.join(p(f'Welle{i}', 'JGMBlende', True, leben=(9, 11), groesse=(13, 16), wuchs=0.3, alpha=((0, 0), (0.95, 3), (0, 11)), pause=14, spaeter=1 + i * 3, **steht) for i in range(5))
        # ---- Danach glühen die leeren Zellen nach und dampfen
        + p('Dampf', 'EXSmokePuff', shader='ALPHA', leben=(26, 44), system=100, groesse=(1.6, 2.8), wuchs=0.30, alpha=((0, 0), (0.30, 4), (0.14, 22), (0, 44)), farben=(((236, 236, 240), 0),), pause=(4, 8), spaeter=(0, 12),
            tempo=((-0.2, 0.2), (-0.2, 0.2), (0.3, 0.8)), dreh=0.05, trift=(0, 0, 0.18), stufe='CONSTANT')
        # ---- Magnetwurf: Ring und Funken nach oben, kein Feuer
        + p('Stern', 'JGMStern', True, leben=(3, 5), groesse=(22, 30), wuchs=2, alpha=((1, 0), (0, 5)))
        + p('Wurfring', 'JGMRing', True, leben=(7, 9), groesse=(4, 6), wuchs=2.4, wuchsdaempfung=0.92, alpha=((0.9, 0), (0.4, 4), (0, 9)))
        + p('Wurffunken', 'EXFuzzyDot', True, leben=(8, 15), groesse=(0.9, 1.7), alpha=((1, 0), (0.8, 8), (0, 15)), anzahl=(4, 6), tempo=((-0.5, 0.5), (-0.5, 0.5), (1.5, 4.2)), bremse=0.94)
        # ---- Zündung in der Luft: Blitz, Druckring, Abgasstoß
        + p('Zuendstern', 'JGMStern', True, leben=(4, 6), groesse=(34, 46), wuchs=2, alpha=((1, 0), (0.7, 2), (0, 6)))
        + p('Zuendkern', 'JGMBlende', leben=(3, 4), groesse=(15, 20), alpha=((1, 0), (0, 4)))
        + p('Druckring', 'JGMRing', True, leben=(11, 13), groesse=(5, 7), wuchs=3.4, wuchsdaempfung=0.93, alpha=((0.9, 0), (0.45, 6), (0, 13)))
        + p('Stoss', 'EXSmokePuff', shader='ALPHA', leben=(20, 34), groesse=(4, 6), wuchs=0.5, wuchsdaempfung=0.95, alpha=((0, 0), (0.30, 3), (0.14, 14), (0, 34)), farben=(((190, 188, 194), 0), ((130, 129, 133), 18)), anzahl=2,
            tempo=(0.2, 0.7), bremse=0.92, dreh=0.05)
        # ---- Flug: lange Leuchtspur, helle Flamme am Heck
        + p('Spur', 'EXFuzzyDot', True, leben=(22, 32), system=0, groesse=(2.0, 2.7), wuchs=-0.05, alpha=((0.85, 0), (0.42, 12), (0, 32)), anzahl=5, stufe='WEAPON_TRAIL')
        + p('Glut', 'JGMBlende', True, leben=(2, 3), system=0, groesse=(9, 12), alpha=((0.8, 0), (0, 3)), stufe='WEAPON_TRAIL')
        # ---- Sturz: alle zugleich, ein greller Punkt je Rakete
        + p('Sturzstern', 'JGMStern', True, leben=(6, 8), groesse=(40, 54), wuchs=1.5, alpha=((1, 0), (0.7, 3), (0, 8)))
        + p('Sturzring', 'JGMRing', True, leben=(8, 10), groesse=(4, 6), wuchs=2.8, wuchsdaempfung=0.93, alpha=((0.8, 0), (0, 10)))
        # ---- Einschlag: Blitz, Plasmakuppel, Druckwelle, Entladung, Funken, Rauch
        + p('Blitz', 'JGMStern', True, leben=(4, 6), groesse=(52, 68), wuchs=5, alpha=((1, 0), (0.8, 2), (0, 6)))
        + p('Weiss', 'JGMBlende', leben=(4, 5), groesse=(28, 36), wuchs=-1, alpha=((1, 0), (0, 5)))
        + p('Schein', 'JGMBlende', True, leben=(12, 16), groesse=(50, 62), wuchs=1.5, alpha=((0.40, 0), (0.22, 6), (0, 16)))
        + p('Plasma', 'JGMKugel', True, leben=(10, 18), groesse=(8, 13), wuchs=1.3, wuchsdaempfung=0.88, alpha=((0.9, 0), (0.6, 7), (0, 18)), anzahl=(3, 4), tempo=((-0.8, 0.8), (-0.8, 0.8), (0.3, 1.5)), kugel=3, bremse=0.92, dreh=0.1)
        + p('Feuer', 'JGMKugel', leben=(12, 20), groesse=(5, 9), wuchs=1.0, wuchsdaempfung=0.88, alpha=((0.9, 0), (0.6, 8), (0, 20)), farben=FEUER, anzahl=(1, 2), tempo=((-0.5, 0.5), (-0.5, 0.5), (0.5, 1.4)), kugel=3, dreh=0.06)
        + p('Welle', 'JGMRing', True, leben=(12, 14), groesse=(6, 9), wuchs=4.6, wuchsdaempfung=0.92, alpha=((0.9, 0), (0.5, 6), (0, 14)))
        + p('Nachglut', 'JGMBlende', True, leben=(50, 80), groesse=(20, 26), alpha=((0.55, 0), (0.34, 24), (0, 80)))
        + p('Entladung', 'JGMBlitze', True, leben=(3, 5), system=16, groesse=(16, 32), wuchs=1.2, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(3, 6), kugel=8)
        + p('Funken', 'EXFuzzyDot', True, leben=(16, 32), groesse=(1.2, 2.2), alpha=((1, 0), (1, 16), (0, 32)), anzahl=(7, 11), tempo=((-2.2, 2.2), (-2.2, 2.2), (1.2, 4.6)), bremse=0.96, schwer=0.14)
        + p('Rauch', 'EXSmokePuf07', shader='ALPHA', leben=(45, 80), groesse=(7, 11), wuchs=0.7, wuchsdaempfung=0.96, alpha=((0, 0), (0.42, 6), (0.22, 36), (0, 80)), farben=(((104, 92, 88), 0), ((44, 42, 44), 14), ((72, 71, 74), 56)),
            anzahl=(1, 2), tempo=((-0.3, 0.3), (-0.3, 0.3), (0.3, 0.9)), kugel=3, bremse=0.95, dreh=0.02, trift=(0, 0, 0.08), wind='PingPong'))


def hagel_listen():
    liste = functools.partial(_liste, wer='Hagel')
    return (liste('Laden', _ton('JGHagelLaden'), _licht(90, 300, an=1300))
            + liste('Start', _licht(48, 130), 'Stern', 'Wurfring', 'Wurffunken')
            + liste('Zuendung', _ton('JGHagelZuendung'), 'Zuendstern', 'Zuendkern', 'Druckring', 'Stoss')
            + liste('Sturz', _ton('JGHagelSturz'), 'Sturzstern', 'Sturzring')
            + liste('Einschlag', _ton('JGHagelEinschlag'), _licht(80, 380), ('ViewShake', dict(Type='SUBTLE')), ('TerrainScorch', dict(Type='RANDOM', Radius=7)),
                    'Blitz', 'Weiss', 'Schein', 'Plasma', 'Feuer', 'Welle', 'Nachglut', 'Entladung', 'Funken', 'Rauch'))


def fressdrohne_partikel():
    p = functools.partial(partikel, wer='Fressdrohne')
    span = dict(farben=(((255, 236, 190), 0), ((255, 160, 60), 10), ((190, 62, 12), 24)))
    return (
        p('Schein', 'JGMBlende', True, leben=(6, 8), system=0, groesse=(12, 15), alpha=((0, 0), (0.42, 3), (0, 8)), pause=(2, 3), stufe='CONSTANT')
        + p('Schneide', 'EXFuzzyDot', leben=(6, 12), system=0, groesse=(0.6, 1.3), alpha=((1, 0), (0, 12)), **span, anzahl=(2, 3), pause=1, tempo=((-1.6, 0.2), (-0.6, 0.6), (0.2, 1.6)), schwer=0.12)
        # ---- Absprung und Biss
        + p('Staub', 'EXSmokePuff', shader='ALPHA', leben=(22, 38), groesse=(5, 9), wuchs=0.6, wuchsdaempfung=0.95, alpha=((0, 0), (0.34, 4), (0, 38)), farben=(((214, 192, 156), 0), ((196, 176, 146), 24)), anzahl=(6, 8),
            tempo=((-1.6, 1.6), (-1.6, 1.6), (0.1, 0.5)), bremse=0.90, dreh=0.05)
        + p('Blitz', 'JGMStern', True, leben=(4, 6), groesse=(26, 36), alpha=((1, 0), (0, 6)))
        + p('Spritzer', 'EXFuzzyDot', leben=(10, 22), groesse=(0.9, 1.9), alpha=((1, 0), (0.9, 12), (0, 22)), **span, anzahl=(14, 18), tempo=((-2.2, 2.2), (-2.2, 2.2), (0.6, 3.2)), bremse=0.96, schwer=0.16)
        + p('Splitter', 'JGMKugel', shader='ALPHA', leben=(14, 26), groesse=(0.7, 1.5), alpha=((1, 0), (1, 14), (0, 26)), farben=(((92, 90, 88), 0), ((52, 50, 50), 24)), anzahl=(2, 4), tempo=((-1.6, 1.6), (-1.6, 1.6), (0.8, 2.6)), schwer=0.16)
        # ---- Der Strahl haelt ein Fahrzeug fest: ein Ring zieht sich darum zusammen
        + p('Fessel', 'JGMRing', True, leben=(9, 10), groesse=(46, 52), wuchs=-3.4, alpha=((0, 0), (0.55, 4), (0, 10)))
        # ---- Es bohrt sich hinein: Funkenkranz, aufgerissenes Blech, Ring
        + p('Kern', 'JGMBlende', leben=(6, 8), groesse=(34, 44), alpha=((1, 0), (0, 8)))
        + p('Hof', 'JGMBlende', True, leben=(12, 16), groesse=(60, 76), wuchs=1, alpha=((0.6, 0), (0, 16)))
        + p('Ring', 'JGMRing', True, leben=(12, 14), groesse=(8, 12), wuchs=4.5, wuchsdaempfung=0.93, alpha=((0.9, 0), (0, 14)))
        + p('Fetzen', 'JGMKugel', leben=(24, 44), groesse=(1.4, 2.8), alpha=((1, 0), (0.9, 24), (0, 44)), **span, anzahl=(9, 12), tempo=((-2.4, 2.4), (-2.4, 2.4), (1.4, 4.2)), bremse=0.975, schwer=0.15, dreh=0.3, spur='Fahne')
        + p('Fahne', 'EXSmokePuf07', shader='ALPHA', leben=(12, 24), system=36, groesse=(1.2, 2.2), wuchs=0.14, alpha=((0, 0), (0.28, 3), (0, 24)), farben=(((255, 150, 60), 0), ((100, 90, 84), 5)), tempo=(0.05, 0.2))
        # ---- Es frisst: Funkenfontäne aus dem Dach, Glut aus allen Ritzen, Entladungen, Qualm
        + p('Fontaene', 'EXFuzzyDot', leben=(12, 26), system=9, groesse=(0.8, 1.8), alpha=((1, 0), (0.95, 14), (0, 26)), **span, anzahl=(3, 5), pause=1, tempo=((-1.0, 1.0), (-1.0, 1.0), (1.8, 4.2)), kugel=2, bremse=0.97, schwer=0.17)
        + p('Glimmen', 'JGMBlende', True, leben=(9, 12), groesse=(38, 50), alpha=((0, 0), (0.5, 4), (0, 12)))
        + p('Bogen', 'JGMBlitze', True, leben=(3, 5), system=8, groesse=(16, 26), wuchs=0.8, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(2, 5), kugel=7)
        + p('Qualm', 'EXSmokePuf07', shader='ALPHA', leben=(40, 66), groesse=(6, 10), wuchs=0.5, wuchsdaempfung=0.97, alpha=((0, 0), (0.42, 8), (0.2, 34), (0, 66)), farben=(((96, 84, 76), 0), ((36, 35, 36), 14), ((70, 70, 72), 50)),
            tempo=((-0.4, 0.4), (-0.4, 0.4), (0.5, 1.1)), kugel=4, bremse=0.98, dreh=0.03, trift=(0, 0, 0.08), wind='PingPong')
        + p('Oel', 'JGMKugel', shader='ALPHA', leben=(20, 34), groesse=(1.0, 2.0), alpha=((0.9, 0), (0.9, 20), (0, 34)), farben=(((24, 20, 18), 0), ((24, 20, 18), 30)), anzahl=(1, 3), tempo=((-1.4, 1.4), (-1.4, 1.4), (1.0, 2.8)), schwer=0.16))


def zecke_partikel():
    """Festgekrallt entlaedt sich die Spule ins Fahrzeug: Boegen nach allen Seiten, ein pulsierender Schein, Wellen."""
    p = functools.partial(partikel, wer='Zecke')
    return (p('Schein', 'JGMBlende', True, leben=(8, 10), system=0, groesse=(20, 26), alpha=((0, 0), (0.6, 4), (0, 10)), pause=(5, 7))
            + p('Entladung', 'JGMBlitze', True, leben=(3, 5), system=0, groesse=(14, 26), wuchs=0.9, alpha=((1, 0), (0.2, 2), (0.9, 3), (0, 5)), pause=(1, 4), kugel=9))


def jet_partikel():
    """Raptor, Abfangjäger und Bomber: Triebwerke, Nachbrenner, Raketenspuren, Einschläge, die Plasmabombe."""
    p = functools.partial(partikel, wer='Jet')
    return (
        # ---- Triebwerk im Flug und Nachbrenner beim Angriff
        p('Abgas', 'EXFuzzyDot', True, leben=(5, 9), system=0, groesse=(3.0, 4.0), wuchs=-0.26, alpha=((0.55, 0), (0.2, 5), (0, 9)), anzahl=4, stufe='WEAPON_TRAIL')
        + p('Duese', 'JGMBlende', True, leben=(2, 3), system=0, groesse=(7, 9), alpha=((0.8, 0), (0, 3)), stufe='WEAPON_TRAIL')
        + p('Brenner', 'EXFuzzyDot', True, leben=(9, 15), system=0, groesse=(4.6, 6.0), wuchs=-0.28, alpha=((0.85, 0), (0.4, 7), (0, 15)), anzahl=6, stufe='WEAPON_TRAIL')
        + p('Brennkern', 'JGMStern', True, leben=(2, 3), system=0, groesse=(17, 24), alpha=((0.9, 0), (0, 3)), stufe='WEAPON_TRAIL')
        # ---- Schubgebläse des Transporters: Schein und Lichtfetzen nach unten
        + p('Schub', 'JGMBlende', True, leben=(7, 11), system=0, groesse=(9, 13), wuchs=-0.5, alpha=((0.30, 0), (0, 11)), pause=(1, 2), tempo=((-0.1, 0.1), (-0.1, 0.1), (-1.5, -0.9)), stufe='CONSTANT')
        # ---- Ionenrakete des Raptors: Spur mit kleinen Entladungen; am Ziel laufen Bögen über die Panzerung (die Artillerie ist gestört)
        + p('IonSpur', 'EXFuzzyDot', True, leben=(12, 20), system=0, groesse=(2.2, 3.0), wuchs=-0.10, alpha=((0.8, 0), (0.4, 8), (0, 20)), anzahl=8, stufe='WEAPON_TRAIL')
        + p('IonGlut', 'JGMBlitze', True, leben=(2, 3), system=0, groesse=(7, 13), alpha=((1, 0), (0, 3)), pause=1, stufe='WEAPON_TRAIL')
        + p('IonBlitz', 'JGMStern', True, leben=(4, 6), groesse=(40, 54), wuchs=3, alpha=((1, 0), (0.7, 2), (0, 6)))
        + p('IonKern', 'JGMBlende', leben=(3, 4), groesse=(22, 28), wuchs=-2, alpha=((1, 0), (0, 4)))
        + p('IonBogen', 'JGMBlitze', True, leben=(3, 5), system=28, groesse=(16, 32), wuchs=0.8, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 4), kugel=8)
        + p('IonRing', 'JGMRing', True, leben=(9, 11), groesse=(7, 10), wuchs=4.6, wuchsdaempfung=0.92, alpha=((0.8, 0), (0, 11)))
        + p('IonFunken', 'EXFuzzyDot', True, leben=(14, 26), groesse=(1.1, 2.0), alpha=((1, 0), (0.9, 14), (0, 26)), anzahl=(9, 13), tempo=((-2, 2), (-2, 2), (0.8, 3.4)), bremse=0.95, schwer=0.14)
        # ---- Luftrakete des Abfangjägers: heller Schweif mit feinem Rauch, am Ziel eine kleine Luftexplosion
        + p('LuftSpur', 'EXFuzzyDot', True, leben=(7, 12), system=0, groesse=(1.7, 2.3), wuchs=-0.10, alpha=((0.95, 0), (0, 12)), anzahl=8, stufe='WEAPON_TRAIL')
        + p('LuftRauch', 'EXSmokePuff', shader='ALPHA', leben=(30, 46), system=0, groesse=(1.8, 2.6), wuchs=0.10, alpha=((0.0, 0), (0.24, 4), (0, 46)), farben=(((205, 205, 212), 0),), anzahl=4, stufe='WEAPON_TRAIL')
        + p('LuftBall', 'JGMKugel', leben=(10, 17), groesse=(8, 12), wuchs=1.4, wuchsdaempfung=0.88, alpha=((0.95, 0), (0.7, 6), (0, 17)), farben=FEUER, anzahl=(2, 3), tempo=(0.2, 0.9), kugel=2.5, dreh=0.06)
        + p('LuftRing', 'JGMRing', True, leben=(8, 10), groesse=(8, 11), wuchs=5.6, wuchsdaempfung=0.92, alpha=((0.8, 0), (0, 10)))
        + p('LuftSplitter', 'EXFuzzyDot', True, leben=(12, 22), groesse=(1.2, 2.2), alpha=((1, 0), (1, 10), (0, 22)), anzahl=(9, 13), tempo=(1.6, 4.2), bremse=0.95, schwer=0.05)
        # ---- Plasmabombe im Fall: Kugel aus Licht mit Bögen und Schweif
        + p('BombeKern', 'JGMBlende', True, leben=(2, 3), system=0, groesse=(24, 30), alpha=((0.9, 0), (0, 3)), stufe='WEAPON_TRAIL')
        + p('BombeWeiss', 'JGMBlende', leben=(2, 3), system=0, groesse=(9, 11), alpha=((1, 0), (0, 3)), stufe='WEAPON_TRAIL')
        + p('BombeBogen', 'JGMBlitze', True, leben=(2, 4), system=0, groesse=(18, 30), alpha=((1, 0), (0, 4)), pause=(0, 1), stufe='WEAPON_TRAIL')
        + p('BombeSchweif', 'JGMKugel', True, leben=(12, 22), system=0, groesse=(6, 9), wuchs=-0.25, alpha=((0.6, 0), (0.3, 9), (0, 22)), anzahl=3, dreh=0.1, stufe='WEAPON_TRAIL')
        # ---- Einschlag: Blitz, aufquellende Kuppel aus Licht, drei Druckwellen, Säule, Bögen am Boden, glühende Brocken mit Fahnen, Schmelze, Pilz aus Rauch
        + p('Blitz', 'JGMStern', True, leben=(6, 8), groesse=(150, 190), wuchs=9, alpha=((1, 0), (0.9, 3), (0, 8)))
        + p('Weiss', 'JGMBlende', leben=(6, 8), groesse=(96, 116), wuchs=-4, alpha=((1, 0), (1, 3), (0, 8)))
        + p('Schein', 'JGMBlende', True, leben=(30, 38), groesse=(170, 210), wuchs=2, alpha=((0.6, 0), (0.32, 14), (0, 38)))
        + p('Kuppel', 'JGMKugel', True, leben=(20, 34), system=6, groesse=(20, 30), wuchs=3.0, wuchsdaempfung=0.90, alpha=((0.95, 0), (0.6, 12), (0, 34)), anzahl=(4, 5), tempo=((-2.0, 2.0), (-2.0, 2.0), (0.3, 2.8)), kugel=6, bremse=0.91, dreh=0.08)
        + p('Feuer', 'JGMKugel', leben=(26, 42), system=5, groesse=(12, 19), wuchs=1.9, wuchsdaempfung=0.92, alpha=((0.95, 0), (0.75, 16), (0, 42)), farben=((FEUER[0][0], 0), (FEUER[1][0], 13), (FEUER[2][0], 28), (FEUER[3][0], 42)), anzahl=(3, 4),
            tempo=((-1.5, 1.5), (-1.5, 1.5), (0.8, 3.2)), kugel=6, bremse=0.94, dreh=0.05)
        + p('Saeule', 'JGMKugel', True, leben=(16, 26), system=14, groesse=(10, 15), wuchs=0.6, alpha=((0.8, 0), (0.5, 10), (0, 26)), anzahl=2, tempo=((-0.3, 0.3), (-0.3, 0.3), (2.6, 5.4)), kugel=4, bremse=0.95, dreh=0.12)
        + p('Welle', 'JGMRing', True, leben=(20, 24), system=13, groesse=(14, 20), wuchs=9.5, wuchsdaempfung=0.945, alpha=((1, 0), (0.6, 9), (0, 24)), pause=5)
        + p('Bogen', 'JGMBlitze', True, leben=(3, 6), system=34, groesse=(40, 80), wuchs=2, alpha=((1, 0), (0.2, 2), (0.9, 3), (0, 6)), pause=(1, 2), kugel=18)
        + p('Brocken', 'JGMKugel', leben=(44, 74), groesse=(3.2, 5.6), wuchs=-0.03, alpha=((1, 0), (0.9, 44), (0, 74)), farben=(((255, 220, 150), 0), ((255, 130, 40), 26), ((160, 46, 10), 64)), anzahl=(10, 14), tempo=((-2.6, 2.6), (-2.6, 2.6), (2.2, 5.0)),
            bremse=0.98, schwer=0.12, dreh=0.3, spur='Fahne')
        + p('Fahne', 'EXFuzzyDot', True, leben=(12, 20), system=62, groesse=(2.4, 3.6), wuchs=-0.12, alpha=((0.6, 0), (0, 20)), anzahl=1)
        + p('Regen', 'EXFuzzyDot', True, leben=(26, 52), system=4, groesse=(1.4, 2.8), alpha=((1, 0), (1, 26), (0, 52)), anzahl=(12, 16), tempo=((-4, 4), (-4, 4), (1.6, 6.4)), bremse=0.965, schwer=0.13)
        + p('Schmelze', 'JGMBlende', True, leben=(110, 150), groesse=(50, 60), wuchs=0.05, alpha=((0.7, 0), (0.42, 60), (0, 150)))
        + p('Pilz', 'EXSmokePuf07', shader='ALPHA', leben=(100, 170), system=12, spaeter=(5, 9), groesse=(16, 24), wuchs=1.2, wuchsdaempfung=0.97, alpha=((0, 0), (0.55, 10), (0.32, 70), (0, 170)),
            farben=(((140, 98, 74), 0), ((42, 40, 42), 22), ((72, 71, 74), 120)), anzahl=(1, 2), tempo=((-0.7, 0.7), (-0.7, 0.7), (0.6, 2.2)), kugel=8, bremse=0.96, dreh=0.02, trift=(0, 0, 0.10), wind='PingPong')
        + p('Staub', 'EXSmokePuff', shader='ALPHA', leben=(44, 76), groesse=(12, 18), wuchs=1.4, wuchsdaempfung=0.95, alpha=((0, 0), (0.4, 6), (0.2, 34), (0, 76)), farben=(((214, 190, 152), 0), ((196, 176, 146), 34)), anzahl=(14, 18),
            tempo=((-4.4, 4.4), (-4.4, 4.4), (0.05, 0.8)), bremse=0.91, dreh=0.04, trift=(0, 0, 0.05)))


def kapsel_partikel():
    """Landekapsel des Exosuit-Abwurfs: Bremstriebwerke, glühender Hitzeschild mit Rauchfahne, Aufschlag, Dampf beim Aufklappen."""
    p = functools.partial(partikel, wer='Kapsel')
    unten = lambda a, b: ((-0.15, 0.15), (-0.15, 0.15), (-b, -a))          # noqa: E731
    return (
        p('Schub', 'EXFuzzyDot', True, leben=(8, 13), system=0, groesse=(4.6, 6.2), wuchs=-0.24, alpha=((0.9, 0), (0.45, 6), (0, 13)), anzahl=5, tempo=unten(1.6, 3.0), stufe='WEAPON_TRAIL')
        + p('Duese', 'JGMStern', True, leben=(2, 3), system=0, groesse=(16, 24), alpha=((1, 0), (0, 3)), stufe='WEAPON_TRAIL')
        + p('Glut', 'JGMKugel', leben=(9, 16), system=0, groesse=(9, 13), wuchs=-0.2, alpha=((0.9, 0), (0.5, 7), (0, 16)), farben=FEUER, anzahl=3, tempo=((-0.3, 0.3), (-0.3, 0.3), (0.6, 1.6)), kugel=5, dreh=0.1, stufe='WEAPON_TRAIL')
        + p('Fahne', 'EXSmokePuf07', shader='ALPHA', leben=(50, 90), system=0, groesse=(7, 11), wuchs=0.28, alpha=((0, 0), (0.42, 6), (0.2, 40), (0, 90)), farben=(((120, 106, 98), 0), ((92, 90, 92), 40)), anzahl=2,
            tempo=((-0.2, 0.2), (-0.2, 0.2), (0.3, 0.8)), kugel=4, dreh=0.03, wind='PingPong', stufe='WEAPON_TRAIL')
        + p('Stern', 'JGMStern', True, leben=(5, 7), groesse=(80, 104), wuchs=5, alpha=((1, 0), (0.8, 3), (0, 7)))
        + p('Ring', 'JGMRing', True, leben=(14, 17), system=7, groesse=(16, 20), wuchs=6.4, wuchsdaempfung=0.93, alpha=((0.9, 0), (0.5, 8), (0, 17)), pause=5)
        + p('Bogen', 'JGMBlitze', True, leben=(3, 5), system=26, groesse=(18, 38), wuchs=1.2, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 3), kugel=12)
        + p('Staub', 'EXSmokePuff', shader='ALPHA', leben=(46, 84), groesse=(10, 16), wuchs=1.1, wuchsdaempfung=0.95, alpha=((0, 0), (0.55, 5), (0.28, 36), (0, 84)), farben=(((206, 184, 148), 0), ((190, 172, 144), 34)), anzahl=(16, 20),
            tempo=((-3.4, 3.4), (-3.4, 3.4), (0.1, 1.0)), kugel=6, bremse=0.91, dreh=0.04)
        + p('Erde', 'JGMKugel', shader='ALPHA', leben=(30, 54), groesse=(1.6, 3.4), alpha=((1, 0), (1, 30), (0, 54)), farben=(((96, 76, 52), 0),), anzahl=(16, 22), tempo=((-2.6, 2.6), (-2.6, 2.6), (2.0, 5.2)), bremse=0.98, schwer=0.17, dreh=0.3)
        + p('Funken', 'EXFuzzyDot', True, leben=(16, 32), system=3, groesse=(1.2, 2.4), alpha=((1, 0), (1, 16), (0, 32)), anzahl=(9, 12), tempo=((-3.2, 3.2), (-3.2, 3.2), (0.8, 4.0)), bremse=0.96, schwer=0.14)
        + p('Dampf', 'EXSmokePuff', shader='ALPHA', leben=(26, 46), system=16, spaeter=(6, 8), groesse=(5, 8), wuchs=0.7, wuchsdaempfung=0.96, alpha=((0, 0), (0.5, 4), (0, 46)), farben=(((226, 230, 238), 0),), anzahl=3,
            tempo=((-2.0, 2.0), (-2.0, 2.0), (0.2, 1.4)), kugel=7, bremse=0.93, dreh=0.05)
        + p('Licht', 'JGMBlende', True, leben=(150, 190), spaeter=8, groesse=(54, 60), alpha=((0, 0), (0.55, 14), (0.4, 110), (0, 190))))


def kapsel_listen():
    liste = functools.partial(_liste, wer='Kapsel')
    return liste('Aufschlag', _ton('JGGoliathEinschlag'), _licht(170, 620), ('ViewShake', dict(Type='NORMAL')), ('TerrainScorch', dict(Type='RANDOM', Radius=22)),
                 'Stern', 'Ring', 'Bogen', 'Staub', 'Erde', 'Funken', 'Dampf', 'Licht')


def plasma_partikel(wer='Atlas', g=1.0):
    """Plasmakanone von Atlas und Super-Mech (g = Größe): Mündung, die fliegende Kugel mit Schweif, der Einschlag mit glühenden Tropfen."""
    p = functools.partial(partikel, wer=wer)
    q = lambda a, b: (a * g, b * g)          # noqa: E731
    gross = g > 1.2
    return (
        # ---- Mündung: Stern, weißer Kern, zähe Plasmafetzen nach vorn, ein Ring, der sich löst, Dunst zur Seite
        p('Stern', 'JGMStern', True, leben=(5, 7), groesse=q(40, 52), wuchs=2.6 * g, alpha=((1, 0), (0.8, 2), (0, 7)))
        + p('Kern', 'JGMBlende', leben=(3, 5), groesse=q(20, 26), alpha=((1, 0), (0.9, 2), (0, 5)))
        + p('Fetzen', 'JGMKugel', True, leben=(6, 11), groesse=q(6, 10), wuchs=0.8 * g, alpha=((0.95, 0), (0.55, 4), (0, 11)), anzahl=(6, 8), tempo=(q(0.8, 5.0), q(-0.8, 0.8), q(-0.7, 0.8)), bremse=0.82, dreh=0.25)
        + p('Kranz', 'JGMRing', True, leben=(6, 8), groesse=q(7, 9), wuchs=3.4 * g, wuchsdaempfung=0.90, alpha=((0.75, 0), (0.4, 4), (0, 8)))
        + p('Zucken', 'JGMBlitze', True, leben=(2, 4), system=5 if not gross else 9, groesse=q(13, 22), wuchs=0.8, alpha=((1, 0), (0.3, 1), (0.8, 2), (0, 4)), pause=(1, 2), kugel=2.5 * g)
        + p('Dunst', 'EXSmokePuff', shader='ALPHA', leben=(24, 40), groesse=q(5, 8), wuchs=0.8 * g, wuchsdaempfung=0.95, alpha=((0, 0), (0.34, 3), (0.18, 16), (0, 40)), farben=(((176, 176, 186), 0), ((112, 112, 118), 20)), anzahl=(3, 4),
            tempo=(q(0.1, 1.2), q(-1.4, 1.4), q(-0.5, 1.0)), bremse=0.90, dreh=0.05, trift=(0, 0, 0.12))
        # ---- Geschoss: Kugel mit weißem Herzen und flackernden Bögen, dahinter ein Schweif, der sich verdünnt
        + p('Kugel', 'JGMKugel', True, leben=(2, 3), system=0, groesse=q(9, 12), alpha=((1, 0), (0.6, 2), (0, 3)), anzahl=2, dreh=0.4, stufe='WEAPON_TRAIL')
        + p('Herz', 'JGMBlende', leben=(2, 2), system=0, groesse=q(8, 10), alpha=((1, 0), (0, 2)), stufe='WEAPON_TRAIL')
        + p('Hof', 'JGMBlende', True, leben=(2, 3), system=0, groesse=q(24, 32), alpha=((0.6, 0), (0, 3)), stufe='WEAPON_TRAIL')
        + p('Bogen', 'JGMBlitze', True, leben=(2, 3), system=0, groesse=q(12, 18), alpha=((0.9, 0), (0, 3)), dreh=0.6, stufe='WEAPON_TRAIL')
        + p('Schweif', 'JGMKugel', True, leben=(7, 12), system=0, groesse=q(6.5, 8.5), wuchs=-0.5 * g, dreh=0.2, alpha=((0.85, 0), (0.4, 6), (0, 14)), anzahl=round(8 * g), stufe='WEAPON_TRAIL')
        + p('Funkeln', 'EXFuzzyDot', True, leben=(12, 24), system=0, groesse=q(0.8, 1.6), alpha=((1, 0), (0.8, 12), (0, 24)), anzahl=2, tempo=((-0.5, 0.5), (-0.5, 0.5), (-0.4, 0.5)), schwer=0.03, stufe='WEAPON_TRAIL')
        # ---- Einschlag: Blitz, aufquellende Plasmablase, Bodenring, Entladungen, glühende Tropfen, die nachleuchten, Qualm
        + p('Blitz', 'JGMStern', True, leben=(4, 6), groesse=q(54, 70), wuchs=5 * g, alpha=((1, 0), (0.8, 2), (0, 6)))
        + p('Weiss', 'JGMBlende', leben=(4, 5), groesse=q(32, 40), wuchs=-2, alpha=((1, 0), (0, 5)))
        + p('Schein', 'JGMBlende', True, leben=(12, 18), groesse=q(60, 76), wuchs=1.4, alpha=((0.5, 0), (0.25, 7), (0, 18)))
        + p('Blase', 'JGMKugel', True, leben=(9, 16), groesse=q(9, 14), wuchs=1.7 * g, wuchsdaempfung=0.87, alpha=((0.95, 0), (0.6, 6), (0, 16)), anzahl=(5, 7), tempo=(q(-0.9, 0.9), q(-0.9, 0.9), q(0.1, 1.2)), kugel=2.5 * g, bremse=0.90, dreh=0.12)
        + p('Welle', 'JGMRing', True, leben=(9, 12), groesse=q(8, 10), wuchs=5.0 * g, wuchsdaempfung=0.91, alpha=((0.9, 0), (0.45, 5), (0, 12)))
        + p('Entladung', 'JGMBlitze', True, leben=(3, 5), system=10 if not gross else 22, groesse=q(20, 34), wuchs=1.2, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 3), kugel=5 * g)
        + p('Tropfen', 'EXFuzzyDot', True, leben=(26, 46), groesse=q(2.0, 3.4), wuchs=-0.03, alpha=((1, 0), (0.95, 24), (0, 46)), anzahl=(9, 13) if not gross else (15, 20), tempo=(q(-1.8, 1.8), q(-1.8, 1.8), q(1.0, 3.4)), bremse=0.97, schwer=0.15,
            spur='Faden')
        + p('Faden', 'EXFuzzyDot', True, leben=(5, 9), system=30, groesse=q(1.2, 1.8), wuchs=-0.12, alpha=((0.6, 0), (0, 9)))
        + p('Nachglut', 'JGMBlende', True, leben=(34, 48), groesse=q(26, 32), alpha=((0, 0), (0.42, 4), (0.24, 22), (0, 48)))
        + p('Qualm', 'EXSmokePuf07', shader='ALPHA', leben=(44, 76), groesse=q(7, 11), wuchs=0.8 * g, wuchsdaempfung=0.96, alpha=((0, 0), (0.44, 6), (0.24, 36), (0, 76)), farben=(((104, 98, 100), 0), ((50, 48, 52), 14), ((78, 77, 80), 56)),
            anzahl=(2, 3) if not gross else (4, 5), tempo=((-0.35, 0.35), (-0.35, 0.35), (0.3, 0.9)), kugel=3 * g, bremse=0.95, dreh=0.02, trift=(0, 0, 0.08), wind='PingPong'))


def plasma_listen(wer='Atlas', g=1.0):
    liste, vorn = functools.partial(_liste, wer=wer), functools.partial(_vorn, wer=wer)
    ruck = (('ViewShake', dict(Type='SUBTLE')),) if g > 1.2 else ()
    return (liste('Feuer', _licht(round(70 * g), 200, 120), *ruck, 'Stern', 'Kern', vorn('Fetzen'), 'Kranz', 'Zucken', vorn('Dunst', -2))
            + liste('Treffer', _ton('JG' + ('Mech' if g > 1.2 else 'Atlas') + 'Einschlag'), _licht(round(80 * g), 340, 95), *ruck, ('TerrainScorch', dict(Type='RANDOM', Radius=round(9 * g))),
                    'Blitz', 'Weiss', 'Schein', 'Blase', 'Welle', 'Entladung', 'Tropfen', 'Nachglut', 'Qualm'))


def gauss_partikel():
    """Pulsgewehr des Cyborgs (viele schießen zugleich, darum wenige Partikel) und Gaußkanone des Vanguard: trockener Schlag, glühender Pfeil, Funken statt Feuer."""
    c, v = functools.partial(partikel, wer='Cyborg'), functools.partial(partikel, wer='Vanguard')
    return (
        c('Stern', 'JGMStern', True, leben=(3, 4), groesse=(8, 11), wuchs=0.8, alpha=((1, 0), (0, 4)))
        + c('Kern', 'JGMBlende', leben=(2, 3), groesse=(4, 5.5), alpha=((1, 0), (0, 3)))
        + c('Einschlag', 'JGMStern', True, leben=(3, 5), groesse=(7, 11), wuchs=0.7, alpha=((1, 0), (0, 5)))
        + c('Spritzer', 'EXFuzzyDot', True, leben=(6, 11), groesse=(0.6, 1.1), alpha=((1, 0), (0.8, 6), (0, 11)), anzahl=(2, 4), tempo=((-0.9, 0.9), (-0.9, 0.9), (0.4, 1.8)), schwer=0.12)
        # ---- Gaußkanone
        + v('Stern', 'JGMStern', True, leben=(4, 6), groesse=(38, 48), wuchs=2.6, alpha=((1, 0), (0.7, 2), (0, 6)))
        + v('Kern', 'JGMBlende', leben=(3, 4), groesse=(17, 22), alpha=((1, 0), (0, 4)))
        + v('Kranz', 'JGMRing', True, leben=(7, 9), system=4, groesse=(5, 7), wuchs=2.7, wuchsdaempfung=0.90, alpha=((0.85, 0), (0.4, 4), (0, 9)), pause=3)
        + v('Funken', 'EXFuzzyDot', True, leben=(7, 14), groesse=(0.9, 1.9), alpha=((1, 0), (0.9, 6), (0, 14)), anzahl=(9, 14), tempo=((3, 10), (-1.4, 1.4), (-1.4, 1.4)), bremse=0.88, schwer=0.05)
        + v('Zucken', 'JGMBlitze', True, leben=(2, 4), system=8, groesse=(9, 15), wuchs=0.5, alpha=((1, 0), (0.3, 1), (0.8, 2), (0, 4)), pause=(2, 3), kugel=2)
        + v('Dunst', 'EXSmokePuff', shader='ALPHA', leben=(24, 40), groesse=(6, 9), wuchs=0.9, wuchsdaempfung=0.95, alpha=((0, 0), (0.36, 3), (0.18, 16), (0, 40)), farben=(((172, 170, 170), 0), ((116, 115, 118), 20)), anzahl=(3, 4),
            tempo=((0.1, 1.4), (-1.5, 1.5), (-0.6, 1.0)), bremse=0.90, dreh=0.05, trift=(0, 0, 0.12))
        + v('Pfeil', 'JGMBlende', leben=(2, 2), system=0, groesse=(5, 6), alpha=((1, 0), (0, 2)), stufe='WEAPON_TRAIL')
        + v('Hof', 'JGMBlende', True, leben=(2, 3), system=0, groesse=(15, 20), alpha=((0.7, 0), (0, 3)), stufe='WEAPON_TRAIL')
        + v('Spur', 'EXFuzzyDot', True, leben=(6, 10), system=0, groesse=(3.0, 3.8), wuchs=-0.26, alpha=((0.9, 0), (0.45, 4), (0, 10)), anzahl=10, stufe='WEAPON_TRAIL')
        + v('Blitz', 'JGMStern', True, leben=(4, 6), groesse=(38, 50), wuchs=3.4, alpha=((1, 0), (0.7, 2), (0, 6)))
        + v('Weiss', 'JGMBlende', leben=(3, 4), groesse=(20, 26), alpha=((1, 0), (0, 4)))
        + v('Welle', 'JGMRing', True, leben=(8, 10), groesse=(5, 7), wuchs=3.4, wuchsdaempfung=0.90, alpha=((0.8, 0), (0.4, 4), (0, 10)))
        + v('Regen', 'EXFuzzyDot', True, leben=(16, 30), groesse=(1.0, 2.0), alpha=((1, 0), (1, 16), (0, 30)), anzahl=(12, 17), tempo=((-2.2, 2.2), (-2.2, 2.2), (0.8, 3.8)), bremse=0.96, schwer=0.14)
        + v('Glut', 'JGMKugel', leben=(9, 15), groesse=(6, 9), wuchs=1.0, wuchsdaempfung=0.88, alpha=((0.9, 0), (0.6, 5), (0, 15)), farben=FEUER, anzahl=(2, 3), tempo=((-0.5, 0.5), (-0.5, 0.5), (0.3, 1.2)), kugel=2, dreh=0.08)
        + v('Qualm', 'EXSmokePuf07', shader='ALPHA', leben=(36, 62), groesse=(6, 9), wuchs=0.7, wuchsdaempfung=0.96, alpha=((0, 0), (0.42, 5), (0.22, 30), (0, 62)), farben=(((108, 98, 90), 0), ((54, 52, 52), 12), ((80, 79, 80), 46)),
            anzahl=(2, 3), tempo=((-0.3, 0.3), (-0.3, 0.3), (0.3, 0.8)), kugel=2, bremse=0.95, dreh=0.02, trift=(0, 0, 0.07), wind='PingPong'))


def gauss_listen():
    c, v, vorn = functools.partial(_liste, wer='Cyborg'), functools.partial(_liste, wer='Vanguard'), functools.partial(_vorn, wer='Vanguard')
    return (c('Feuer', _licht(22, 90, 110), 'Stern', 'Kern', ('Tracer', dict(DecayAt=0.9, Length=15, Width=0.6, Color='R:255 G:255 B:255', Speed=560, PlayerColored='Yes')))
            + c('Treffer', 'Einschlag', 'Spritzer')
            + v('Feuer', _licht(65, 180, 120), 'Stern', 'Kern', 'Kranz', vorn('Funken'), 'Zucken', vorn('Dunst', -2))
            + v('Treffer', _ton('JGVanguardEinschlag'), _licht(62, 280, 110), ('TerrainScorch', dict(Type='RANDOM', Radius=7)), 'Blitz', 'Weiss', 'Welle', 'Regen', 'Glut', 'Qualm'))


SCHIENEN = (('Titan', 0.55), ('Turm', 0.9), ('Artillerie', 1.35))      # Schienenkanonen und ihre Größe; Goliath hat eigene Effekte


def schienen_partikel(wer, g):
    """Schienenkanone: Lichtstern, Ring, Funkenstrahl und Entladungen an der Mündung; am Ziel Blitz, Welle, Funkenregen und glühendes Metall. g = Größe."""
    p = functools.partial(partikel, wer='Schiene' + wer)
    q = lambda a, b: (a * g, b * g)
    menge = lambda a, b: (max(1, round(a * g)), max(2, round(b * g)))
    return (
        p('Stern', 'JGMStern', True, leben=(4, 6), groesse=q(56, 70), wuchs=3 * g, alpha=((1, 0), (0.8, 2), (0, 6)))
        + p('Kern', 'JGMBlende', leben=(3, 4), groesse=q(26, 32), alpha=((1, 0), (0, 4)))
        + p('Ring', 'JGMRing', True, leben=(8, 10), system=5, groesse=q(6, 8), wuchs=4.2 * g, wuchsdaempfung=0.91, alpha=((0.9, 0), (0.45, 4), (0, 10)), pause=4)
        + p('Zunge', 'JGMKugel', True, leben=(5, 9), groesse=q(6, 9), wuchs=0.8 * g, wuchsdaempfung=0.93, alpha=((0.9, 0), (0.5, 4), (0, 9)), anzahl=menge(7, 9), tempo=(q(1, 7), q(-0.5, 0.5), q(-0.5, 0.5)), bremse=0.82, dreh=0.2)
        + p('Funken', 'EXFuzzyDot', True, leben=(10, 20), groesse=(1.0, 2.1), alpha=((1, 0), (0.9, 9), (0, 20)), anzahl=menge(14, 20), tempo=(q(3, 11), q(-1.8, 1.8), q(-1.4, 2.0)), bremse=0.90, schwer=0.07)
        + p('Entladung', 'JGMBlitze', True, leben=(2, 4), system=round(8 + 6 * g), groesse=q(15, 27), wuchs=0.9 * g, alpha=((1, 0), (0.2, 1), (0.8, 2), (0, 4)), pause=(1, 3), kugel=3 * g)
        + p('Dunst', 'EXSmokePuff', shader='ALPHA', leben=(26, 44), groesse=q(6, 9), wuchs=0.8 * g, wuchsdaempfung=0.95, alpha=((0, 0), (0.34, 4), (0.17, 20), (0, 44)), farben=(((178, 176, 180), 0), ((114, 113, 117), 22)), anzahl=menge(3, 4),
            tempo=(q(-0.4, 1.8), q(-1.3, 1.3), q(-0.4, 0.9)), bremse=0.90, dreh=0.05, trift=(0, 0, 0.11))
        # ---- Einschlag
        + p('Blitz', 'JGMStern', True, leben=(4, 6), groesse=q(56, 72), wuchs=4.5 * g, alpha=((1, 0), (0.8, 2), (0, 6)))
        + p('Weiss', 'JGMBlende', leben=(4, 5), groesse=q(32, 40), wuchs=-2 * g, alpha=((1, 0), (0, 5)))
        + p('Welle', 'JGMRing', True, leben=(9, 11), groesse=q(7, 10), wuchs=4.8 * g, wuchsdaempfung=0.92, alpha=((0.9, 0), (0.5, 5), (0, 11)))
        + p('Bogen', 'JGMBlitze', True, leben=(3, 5), system=round(8 + 8 * g), groesse=q(16, 30), wuchs=g, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(1, 3), kugel=5 * g)
        + p('Glut', 'JGMKugel', leben=(12, 20), groesse=q(6, 10), wuchs=1.1 * g, wuchsdaempfung=0.88, alpha=((0.9, 0), (0.6, 7), (0, 20)), farben=FEUER, anzahl=menge(2, 4), tempo=((-0.6, 0.6), (-0.6, 0.6), (0.4, 1.5)), kugel=3 * g, dreh=0.07)
        + p('Regen', 'EXFuzzyDot', True, leben=(18, 34), groesse=(1.1, 2.3), alpha=((1, 0), (1, 18), (0, 34)), anzahl=menge(16, 22), tempo=(q(-2.9, 2.9), q(-2.9, 2.9), q(1.0, 4.8)), bremse=0.96, schwer=0.14)
        + p('Metall', 'JGMKugel', leben=(22, 40), groesse=(1.3, 2.6), wuchs=-0.03, alpha=((1, 0), (0.9, 24), (0, 40)), farben=(((255, 226, 160), 0), ((255, 134, 40), 14), ((150, 42, 10), 36)), anzahl=menge(4, 7),
            tempo=(q(-2.2, 2.2), q(-2.2, 2.2), q(1.2, 3.8)), bremse=0.975, schwer=0.15, dreh=0.3)
        + p('Qualm', 'EXSmokePuf07', shader='ALPHA', leben=(48, 80), groesse=q(8, 12), wuchs=0.8 * g, wuchsdaempfung=0.96, alpha=((0, 0), (0.46, 6), (0.25, 38), (0, 80)), farben=(((108, 95, 86), 0), ((46, 44, 45), 14), ((74, 73, 75), 58)),
            anzahl=menge(2, 3), tempo=((-0.35, 0.35), (-0.35, 0.35), (0.3, 1.0)), kugel=3 * g, bremse=0.95, dreh=0.02, trift=(0, 0, 0.08), wind='PingPong'))


def schienen_listen(wer, g):
    liste, vorn = functools.partial(_liste, wer='Schiene' + wer), functools.partial(_vorn, wer='Schiene' + wer)
    ruck = [('ViewShake', dict(Type='SUBTLE'))] if g > 1 else []
    return (liste('Feuer', _licht(round(120 * g), 280, 200), *ruck, 'Stern', 'Kern', 'Ring', vorn('Zunge'), vorn('Funken'), 'Entladung', vorn('Dunst', -3))
            + liste('Treffer', _ton('JGSchieneEinschlag' if g > 0.7 else 'JGVanguardEinschlag'), _licht(round(115 * g), 380, 180), ('TerrainScorch', dict(Type='RANDOM', Radius=round(12 * g))),
                    'Blitz', 'Weiss', 'Welle', 'Bogen', 'Glut', 'Regen', 'Metall', 'Qualm'))


def laser_partikel():
    """Laser: ein Lichtstern am Gerät, am Ziel verdampft Metall: Stern, Tropfen, ein Rauchfaden. Dazu der Knall der Zecke."""
    p, z = functools.partial(partikel, wer='Laser'), functools.partial(partikel, wer='ZeckeKnall')
    return (
        p('Stern', 'JGMStern', True, leben=(5, 7), groesse=(24, 32), wuchs=0.8, alpha=((1, 0), (0.8, 3), (0, 7)))
        + p('Kern', 'JGMBlende', leben=(4, 5), groesse=(9, 12), alpha=((1, 0), (0, 5)))
        + p('Punkt', 'JGMStern', True, leben=(6, 8), groesse=(28, 38), wuchs=0.9, alpha=((1, 0), (0.7, 4), (0, 8)))
        + p('Weiss', 'JGMBlende', leben=(5, 6), groesse=(12, 15), alpha=((1, 0), (0, 6)))
        + p('Tropfen', 'EXFuzzyDot', leben=(16, 30), groesse=(0.9, 1.8), alpha=((1, 0), (1, 16), (0, 30)), farben=(((255, 240, 200), 0), ((255, 160, 50), 9), ((190, 60, 12), 24)), anzahl=(7, 11), tempo=((-1.6, 1.6), (-1.6, 1.6), (0.8, 3.2)), bremse=0.96, schwer=0.14)
        + p('Spritzer', 'EXFuzzyDot', True, leben=(8, 15), groesse=(0.9, 1.7), alpha=((1, 0), (0.9, 7), (0, 15)), anzahl=(5, 8), tempo=((-2, 2), (-2, 2), (0.4, 2.6)), bremse=0.93, schwer=0.1)
        + p('Faden', 'EXSmokePuff', shader='ALPHA', leben=(30, 48), system=10, groesse=(2.2, 3.6), wuchs=0.3, wuchsdaempfung=0.97, alpha=((0, 0), (0.36, 4), (0.18, 24), (0, 48)), farben=(((96, 92, 92), 0), ((140, 139, 141), 30)), pause=(2, 3),
            tempo=((-0.12, 0.12), (-0.12, 0.12), (0.4, 0.8)), dreh=0.04, trift=(0, 0, 0.1))
        # ---- Zecke: die Spule überlädt sich, dann reißt sie auseinander
        + z('Blitz', 'JGMStern', True, leben=(5, 6), groesse=(74, 94), wuchs=6, alpha=((1, 0), (0.8, 2), (0, 6)))
        + z('Weiss', 'JGMBlende', leben=(4, 6), groesse=(44, 54), wuchs=-2, alpha=((1, 0), (0, 6)))
        + z('Kuppel', 'JGMBlende', True, leben=(12, 15), groesse=(40, 50), wuchs=5, wuchsdaempfung=0.9, alpha=((0.6, 0), (0.3, 6), (0, 15)))
        + z('Welle', 'JGMRing', True, leben=(12, 14), system=7, groesse=(8, 11), wuchs=6.2, wuchsdaempfung=0.92, alpha=((1, 0), (0.5, 6), (0, 14)), pause=6)
        + z('Bogen', 'JGMBlitze', True, leben=(3, 5), system=22, groesse=(26, 50), wuchs=1.6, alpha=((1, 0), (0.2, 2), (0.9, 3), (0, 5)), pause=(1, 2), kugel=11)
        + z('Feuer', 'JGMKugel', leben=(14, 24), groesse=(9, 14), wuchs=1.4, wuchsdaempfung=0.88, alpha=((0.95, 0), (0.7, 9), (0, 24)), farben=FEUER, anzahl=(4, 5), tempo=((-0.9, 0.9), (-0.9, 0.9), (0.5, 1.9)), kugel=3, dreh=0.07)
        + z('Funken', 'EXFuzzyDot', True, leben=(20, 38), groesse=(1.3, 2.6), alpha=((1, 0), (1, 20), (0, 38)), anzahl=(22, 30), tempo=((-3.2, 3.2), (-3.2, 3.2), (1.2, 5.2)), bremse=0.96, schwer=0.15)
        + z('Rauch', 'EXSmokePuf07', shader='ALPHA', leben=(55, 95), groesse=(9, 14), wuchs=0.85, wuchsdaempfung=0.96, alpha=((0, 0), (0.5, 7), (0.27, 44), (0, 95)), farben=(((108, 90, 80), 0), ((42, 40, 41), 14), ((72, 71, 73), 66)),
            anzahl=(3, 4), tempo=((-0.5, 0.5), (-0.5, 0.5), (0.4, 1.2)), kugel=4, bremse=0.95, dreh=0.02, trift=(0, 0, 0.08), wind='PingPong'))


def laser_listen():
    p = functools.partial(_liste, wer='Laser')
    treffer = _licht(46, 200, 150), 'Punkt', 'Weiss', 'Tropfen', 'Spritzer', 'Faden'
    return (p('Feuer', _ton('LaserCrusaderWeapon'), _licht(50, 180, 140), 'Stern', 'Kern')
            + p('Luftfeuer', _ton('PaladinPointDefenseLaserPulse'), _licht(40, 140, 130), 'Stern', 'Kern')
            + p('Treffer', *treffer)
            + p('Kleintreffer', _licht(26, 120, 120), 'Punkt', 'Spritzer')
            + _liste('Feuer', _ton('JGZeckeKnall'), _licht(170, 520, 210), ('ViewShake', dict(Type='SUBTLE')), ('TerrainScorch', dict(Type='RANDOM', Radius=14)),
                     'Blitz', 'Weiss', 'Kuppel', 'Welle', 'Bogen', 'Feuer', 'Funken', 'Rauch', wer='ZeckeKnall'))


def _licht(radius, dauer, hell=255, an=0):
    return 'LightPulse', dict(Color=f'R:{hell} G:{hell} B:{hell}', Radius=radius, IncreaseTime=an, DecreaseTime=dauer, PlayerColored='Yes')


def _vorn(name, x=0, wer='Zenit'):
    return 'ParticleSystem', dict(Name=N + wer + name, OrientToObject='Yes', Offset=f'X:{x:.1f} Y:0.0 Z:0.0')


def _ton(name):
    return 'Sound', dict(Name=name)


def effektlisten():
    licht, vorn, ton = _licht, _vorn, _ton
    return (_liste('Feuer', licht(130, 260), 'Stern', 'Kern', vorn('Zunge'), vorn('Flamme'), vorn('Funken'), vorn('Pulver', -2), vorn('Huelse', -29))
            + _liste('Luft', ton('JGZenitBurst'), licht(210, 420), 'Blitz', 'Weiss', 'Nachblitz', 'Schein', 'Ball', 'Welle', 'Entladung', 'Splitter', 'Schweife', 'Knistern', 'Wolke', 'Nachglut')
            + _liste('Abschuss', ton('JGZenitKill'), ('ViewShake', dict(Type='NORMAL')), licht(230, 900), 'TodBall', 'TodWelle', 'TodTeile', 'TodRauch', 'Blitz', 'Weiss', 'Nachblitz', 'Schein', 'Entladung', 'Schweife', 'Knistern'))


def hornisse_listen():
    liste, vorn = functools.partial(_liste, wer='Hornisse'), functools.partial(_vorn, wer='Hornisse')
    spur = 'Tracer', dict(DecayAt=0.9, Length=26, Width=1.1, Color='R:255 G:255 B:255', Speed=620, PlayerColored='Yes')
    brand = 'TerrainScorch', dict(Type='RANDOM', Radius=11)
    return (liste('Feuer', _licht(60, 100), 'Stern', 'Kern', vorn('Zunge'), spur)
            + liste('Treffer', _licht(34, 90), 'Einschlag', 'Spritzer', 'Staub')
            + liste('Start', _licht(80, 180), 'Startblitz', vorn('Startrauch', -14))
            + liste('Plasma', _ton('JGHornisseEinschlag'), _licht(130, 420), brand, 'Blitz', 'Weiss', 'Schein', 'Plasma', 'Feuer', 'Welle', 'Entladung', 'Funken', 'Rauch'))


def jet_listen():
    liste, vorn = functools.partial(_liste, wer='Jet'), functools.partial(_vorn, wer='Jet')
    plasma = ('Blitz', 'Weiss', 'Schein', 'Kuppel', 'Feuer', 'Saeule', 'Welle', 'Bogen', 'Brocken', 'Regen', 'Schmelze', 'Pilz', 'Staub')
    return (liste('RaptorTreffer', _ton('JGHornisseEinschlag'), _licht(105, 420), ('TerrainScorch', dict(Type='RANDOM', Radius=9)), 'IonBlitz', 'IonKern', 'IonBogen', 'IonRing', 'IonFunken')
            + liste('JaegerTreffer', _ton('JGZenitBurst'), _licht(110, 260), 'IonBlitz', 'IonKern', 'LuftBall', 'LuftRing', 'LuftSplitter')
            + liste('BomberEinschlag', _ton('ExplosionCarpetBomb'), _ton('JGSonneEinschlag'), _licht(360, 1500), ('ViewShake', dict(Type='STRONG')), ('TerrainScorch', dict(Type='RANDOM', Radius=34)), *plasma)
            + liste('BomberTod', _ton('JGZenitKill'), _licht(240, 900), ('ViewShake', dict(Type='NORMAL')), 'Blitz', 'Weiss', 'Schein', 'Feuer', 'Welle', 'Bogen', 'Brocken', 'Pilz')
            + liste('JetTod', _ton('JGZenitKill'), _licht(170, 700), 'IonBlitz', 'Weiss', 'Feuer', 'IonBogen', 'LuftRing', 'Brocken', 'Pilz'))


def fressdrohne_listen():
    liste = functools.partial(_liste, wer='Fressdrohne')

    def oben(name):
        return 'ParticleSystem', dict(Name=N + 'Fressdrohne' + name, Offset='X:0.0 Y:0.0 Z:9.0')
    return (liste('Sprung', _ton('JGFressSprung'), _licht(40, 160), 'Staub')
            + liste('Bohrt', _licht(55, 130), 'Spritzer', 'Splitter')
            + liste('Gelaehmt', _licht(50, 210), oben('Bogen'), oben('Fessel'))
            + liste('Eintritt', _ton('JGFressEintritt'), _licht(120, 380), ('ViewShake', dict(Type='SUBTLE')), oben('Kern'), oben('Hof'), oben('Ring'), oben('Fetzen'), oben('Spritzer'))
            + liste('Frisst', _licht(60, 260), oben('Fontaene'), oben('Glimmen'), oben('Bogen'), oben('Qualm'), oben('Oel'))
            + liste('Heraus', _ton('JGFressHeraus'), _licht(130, 460), oben('Kern'), oben('Hof'), oben('Ring'), oben('Fetzen'), oben('Spritzer'), 'Staub')
            + liste('Biss', _ton('JGFressBiss'), _licht(46, 140), 'Blitz', 'Spritzer'))


def goliath_listen():
    liste, vorn = functools.partial(_liste, wer='Goliath'), functools.partial(_vorn, wer='Goliath')
    ruck = 'ViewShake', dict(Type='SUBTLE')
    return (liste('Laden', _ton('JGGoliathLaden'), _licht(95, 180, an=950))
            + liste('Feuer', _licht(230, 420), ruck, 'Stern', 'Kern', 'Schein', vorn('Zunge'), vorn('Funken'), 'Welle', 'Entladung', vorn('Qualm', -4),
                    ('ParticleSystem', dict(Name=N + 'GoliathStaub', Offset='X:0.0 Y:0.0 Z:-14.0')))
            + liste('Treffer', _ton('JGGoliathEinschlag'), _licht(190, 620), ruck, ('TerrainScorch', dict(Type='RANDOM', Radius=17)),
                    'Blitz', 'Weiss', 'Schein', 'Plasma', 'Glut', 'Stoss', 'Bogen', 'Brocken', 'Regen', 'Rauch'))


def sonne_listen():
    liste = functools.partial(_liste, wer='Sonne')
    return (liste('Laden', _ton('JGSonneLaden'), _licht(110, 300, an=1400))
            + liste('Himmel', _licht(120, 260), 'Aufring', 'Auffunken')
            + liste('Einschlag', _ton('JGSonneEinschlag'), _licht(260, 900), ('ViewShake', dict(Type='NORMAL')), 'Blitz', 'Blitzkern', 'Hof', 'Stoss', 'Brocken', 'Staub', 'Spritzer')
            + liste('Brand', _licht(130, 260), 'Fuss', 'Mitte', 'Lohe', 'Feuer', 'Spritzer', 'Rauch')
            + liste('Glut', _licht(210, 300), ('ViewShake', dict(Type='SUBTLE')), 'Fuss', 'Mitte', 'Lohe', 'Feuer', 'Spritzer', 'Rauch', 'Ring', 'Entladung', 'Schmelze')
            + liste('Kuppel', _licht(150, 260), 'Fuss', 'Ring', 'Spritzer', 'Entladung'))
