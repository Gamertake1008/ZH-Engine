"""Schwarzes Napalm bei allen eigenen chinesischen Einheiten mit Feuerwaffen: nach der Aufrüstung feuern sie wie der Drachenpanzer
des Originals mit einer zweiten Fassung ihrer Waffe (blaue Flamme, stärkere Brände), nicht nur mit unsichtbar mehr Schaden.

Den Schaden (125 %) erhöht bei Infanterie und Panzern weiter WeaponBonusUpgrade; der Bomber hatte bisher gar keine Wirkung.
Läuft nach china_luft, china_infanterie und china_panzer."""
import re

from china import P, ersetze, fehler, feld
from china_superwaffen import S0, teilchen

NAPALM = 'Upgrade_ChinaBlackNapalm'
FLAMME = dict(ProjectileObject='DragonTankFlameProjectileUpgraded', FireFX='WeaponFX_DragonTankFlameWeaponUpgraded',
              ProjectileDetonationFX='WeaponFX_DragonTankMissileDetonationUpgraded', ProjectileStreamName='FlamethrowerProjectileStreamUpgraded')
BRAND = dict(ProjectileDetonationFX='WeaponFX_BlackNapalmExplosion', ProjectileDetonationOCL='OCL_FireFieldUpgradedSmall')
KLEIN = dict(ProjectileDetonationFX='FX_JudgementChinaNapalmTreffer')
HANDFLAMME = dict(FLAMME, ProjectileObject='JudgementChinaInfFlammeNapalm')
WAFFEN = {'JudgementChinaInfFlammenwerfer': HANDFLAMME, 'JudgementChinaInfDrache': HANDFLAMME, 'JudgementChinaPzSalamander': FLAMME,
          # viele Raketen auf einen Fleck: eine eigene, kleinere blaue Explosion ohne liegende Brände, sonst wird das Bild weiß
          'JudgementChinaInfDracheZwei': dict(KLEIN, PrimaryDamage='50.0'),
          'JudgementChinaPzHagel': dict(KLEIN, HistoricBonusWeapon='BlackNapalmFirestormSmallCreationWeapon'),
          'JudgementChinaBombenI': dict(BRAND, PrimaryDamage='115.0', SecondaryDamage='50.0')}
EINHEITEN = ('JudgementChinaInfFlammenwerfer', 'Infa_JudgementChinaInfDrache', 'Infa_JudgementChinaPzSalamander', 'Infa_JudgementChinaPzHagel', 'Infa_JudgementChinaBomber')


def waffe_neu(t, felder):
    for k, w in felder.items():
        t = feld(t, k, w) if re.search(rf'^\s*{k}\s*=', t, re.M) else ersetze(t, r'^End\b', f'  {k} = {w}\nEnd')
    return t


def einheit(t):
    satz = re.findall(r'^  WeaponSet\b.*?^  End[ \t]*\n', t, re.S | re.M)
    if len(satz) != 1:
        fehler(f'{t[:60]}: {len(satz)} Waffensätze')
    neu = ersetze(satz[0], r'(Conditions\s*=)[^\n]*', r'\1 PLAYER_UPGRADE')
    neu = re.sub(r'(Weapon\s*=\s*\w+\s+)(\w+)', lambda m: m[1] + m[2] + ('Napalm' if m[2] in WAFFEN else ''), neu)
    neu = ersetze(neu, r'^  End\b', '    WeaponLockSharedAcrossSets = Yes\n  End')
    t = t.replace(satz[0], satz[0] + neu, 1)
    if f'= {NAPALM}' not in '\n'.join(re.findall(r'^  UpgradeCameo.*', t, re.M)):
        n = len(re.findall(r'^  UpgradeCameo', t, re.M)) + 1
        t = ersetze(t, r'^(  DisplayName\b)', rf'  UpgradeCameo{n} = {NAPALM}' + '\n' + r'\1')
    return ersetze(t, r'^(  Geometry\s*=)', f'  Behavior = WeaponSetUpgrade ModuleTag_Napalm\n    TriggeredBy = {NAPALM}\n  End\n' + r'\1')


def treffer():
    """kleine blau-violette Explosion für Waffen, die viele Raketen auf einen Fleck setzen"""
    feuer = teilchen('JudgementChinaNapalmTreffer', 'EXexplo03.tga', 'ADDITIVE', (24, 38), (7, 13), (.25, .5), [(S0, 0), ((70, 50, 190), 3), ((60, 25, 130), 14), (S0, 38)], (3, 4), ('KUGEL', 4),
                     ('AUSSEN', .2, .7, .2, .6), dauer=2, schwere=.03)
    liste = """FXList FX_JudgementChinaNapalmTreffer
  ParticleSystem
    Name = JudgementChinaNapalmTreffer
    Offset = X:0.0 Y:0.0 Z:4.0
  End
  TerrainScorch
    Type = RANDOM
    Radius = 12
  End
  LightPulse
    Color = R:90 G:70 B:255
    Radius = 25
    IncreaseTime = 0
    DecreaseTime = 700
  End
  Sound
    Name = ExplosionFire
  End
End
"""
    kopf = '; Schwarzes Napalm, erzeugt von GameData/Judgement/china_napalm.py\n\n'
    return {f'{P}ParticleSystem\\JudgementChinaNapalm.ini': kopf + feuer, f'{P}FXList\\JudgementChinaNapalm.ini': kopf + liste}


def build_files(ini, dateien):
    aus = treffer()
    da = set()
    for n, t in dateien.items():
        if not isinstance(t, str) or not n.lower().endswith('.ini'):
            continue
        alt = t
        for name, felder in WAFFEN.items():
            m = re.search(rf'^Weapon {name}[ \t]*\n.*?^End[ \t]*\n', t, re.S | re.M)
            if m:
                t = t.replace(m[0], m[0] + '\n' + waffe_neu(m[0].replace(f'Weapon {name}', f'Weapon {name}Napalm', 1), felder), 1)
                da.add(name)
        for name in EINHEITEN:
            m = re.search(rf'^Object {name}[ \t]*\n.*?^End\b', t, re.S | re.M)
            if m:
                t = t.replace(m[0], einheit(m[0]), 1)
                da.add('O ' + name)
        if t != alt:
            aus[n] = t
    fehlt = (set(WAFFEN) | {'O ' + e for e in EINHEITEN}) - da
    if fehlt:
        fehler(f'Schwarzes Napalm: {fehlt} nicht gefunden')
    return aus
