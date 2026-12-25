"""Baukasten für ganz neue Generäle (Schrottbaron: schrottbaron.py, Donner und Blitz: donner.py; Konzept Plan/Neue-Generaele im Vault).

Fahrzeuge und Gebäude entstehen aus eigenen Vorlagen, nur Stimmen und Geräusche kommen aus einer Einheit des Originals.
Soldaten übernehmen die Bewegungen und Tode der Einheit, deren Skelett ihr Modell benutzt.
Modelle: <Modell>, _D beschädigt, _E fast zerstört (Gebäude), _W Wrack (Fahrzeuge), S dahinter Schnee, _N Lichter bei Nacht.
"""
import os
import re

import mercer_general as mg
from china_panzer import zustaende
from mercer_general import ALLE, bloecke, dran, ersetze, felder, ohne_block, original, setze

HIER = os.path.dirname(os.path.abspath(__file__))
BAU = 'AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED'
RAD, KETTE, HALB, LUFT = 'W3DTruckDraw', 'W3DTankDraw', 'W3DTankTruckDraw', 'W3DModelDraw'
ACHSEN = {1: ('Front',), 2: ('Front', 'Rear'), 3: ('Front', 'MidRear', 'Rear'), 4: ('Front', 'MidFront', 'MidRear', 'Rear')}


def fehler(text):
    raise SystemExit(f'general_bau: {mg.GERADE[0]}: {text}')


def modul(art, tag, *zeilen, **w):
    return f'  Behavior = {art} ModuleTag_{tag}\n' + ''.join(f'    {z}\n' for z in zeilen) + ''.join(f'    {k} = {v}\n' for k, v in w.items()) + '  End\n'


def ton(ini, von):
    """Stimmen und Geräusche einer Einheit des Originals"""
    s = original(ini, 'Object', von)
    return ''.join(z.rstrip() + '\n' for z in re.findall(r'^  (?:Voice|Sound)\w*[ \t]*=[^\n]*', s, re.M)) + ''.join(bloecke(s, r'UnitSpecificSounds\b'))


def saetze(*w):
    """je Waffensatz (Bedingung, Zeilen)"""
    return ''.join(f'  WeaponSet\n    Conditions = {b}\n' + ''.join(f'    {z}\n' for z in zeilen) + '  End\n' for b, zeilen in w)


def rohre(waffen):
    """{'PRIMARY': (Mündung, Rohr mit Rückstoß oder None)}"""
    return ''.join(f'      WeaponFireFXBone = {p} {m}\n      WeaponLaunchBone = {p} {m}\n' + (f'      WeaponRecoilBone = {p} {r}\n' if r else '') for p, (m, r) in waffen.items())


def lauf(name, art, *flags, tempo=None):
    return (f'      Animation = {name}\n      AnimationMode = {art}\n' + (f'      Flags = {" ".join(flags)}\n' if flags else '')
            + (f'      AnimationSpeedFactorRange = {tempo} {tempo}\n' if tempo else ''))


def fahrzeugbild(modell, art, waffen=None, turm='', achsen=0, bewegung=(), versteckt='', mehr='', reifen='EXTireTrack.tga'):
    """bewegung: (Bedingung, Bewegung, Art, Flags...), die erste gilt in Ruhe; versteckt: Unternetze, die erst später erscheinen"""
    kopf = (f'      Turret = {turm.split()[0]}\n' + (f'      TurretPitch = {turm.split()[1]}\n' if ' ' in turm else '')) if turm else ''
    kopf += rohre(waffen or {}) + (f'      HideSubObject = {versteckt}\n' if versteckt else '') + mehr
    aus = f'  Draw = {art} ModuleTag_01\n    OkToChangeModelColor = Yes\n'
    for schaden, m in (('', modell), ('REALLYDAMAGED', modell + '_D'), ('RUBBLE', modell + '_D')):
        for bed, name, *rest in bewegung or (('', None),):
            b = f'{bed} {schaden}'.strip()
            aus += f'    {f"ConditionState = {b}" if b else "DefaultConditionState"}\n      Model = {m}\n{kopf}' + (lauf(f'{m}.{m}_{name}', *rest) if name else '') + '    End\n'
    if art in (RAD, HALB):
        aus += f'    TrackMarks = {reifen}\n    Dust = RocketBuggyDust\n    DirtSpray = RocketBuggyDirtSpray\n'
        for i, a in enumerate(ACHSEN[achsen]):
            for j, seite in enumerate(('Left', 'Right')):
                aus += f'    {a[:3] + seite + a[3:] if a.startswith("Mid") else seite + a}TireBone = TIRE{2 * i + j + 1:02}\n'
        aus += '    TireRotationMultiplier = 0.2\n    PowerslideRotationAddition = 0\n'
    if art in (KETTE, HALB):
        aus += ('    TrackMarks = EXTnkTrack.tga\n' if art == KETTE else '') + '    TreadAnimationRate = 2.0\n    TreadDriveSpeedFraction = 0.3\n    TreadPivotSpeedFraction = 0.6\n'
    return aus + '  End\n'


def hausbild(modell, bewegung=(), rauch=1, dampf=(), nacht=True, turm='', waffen=None, mehr='', knochen=()):
    """bewegung wie oben, das Skelett in der Datei heißt aber wie die Bewegung (<Modell>_A.<Modell>_A), sonst steht alles still; steht still, wenn fast zerstört. knochen: Punkte, die die Spiellogik ausliest"""
    kopf = (f'      Turret = {turm.split()[0]}\n' + (f'      TurretPitch = {turm.split()[1]}\n' if ' ' in turm else '') if turm else '') + rohre(waffen or {}) + mehr
    def name(s, sn):
        e = ('', 'D', 'E')[s] + 'S' * sn
        return modell + ('_' + e if e else '')
    brand = ('', '      ParticleSysBone = SMOKE01 SmolderingSmoke\n', ''.join(f'      ParticleSysBone = SMOKE0{i} {p}\n' for i, p in enumerate(('SmolderingSmoke', 'SmolderingFire', 'SmolderingSmoke')[:max(rauch, 1)], 1)))
    qualm = ''.join(f'      ParticleSysBone = {k} {p}\n' for k, p in dampf)
    aus = '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n' + ''.join(f'    ExtraPublicBone = {k}\n' for k in knochen)
    for bed, w, *rest in bewegung or (('', None),):
        aus += zustaende(lambda b, s, sn, _: f'    ConditionState = {(bed + " " + b).strip() or "NONE"}{" RUBBLE" if s == 2 else ""}\n      Model = {name(s, sn)}\n{kopf}'
                         + (lauf(f'{modell}_{w}.{modell}_{w}', *rest) if w else '') + (qualm if s < 2 else '') + brand[s] + '    End\n')
    aus += zustaende(lambda b, s, sn, _: f'    ConditionState = {BAU} {b}'.rstrip() + f'\n      Model = {name(s, sn)}\n{kopf}      Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n    End\n')
    leer = lambda z: zustaende(lambda b, *_: f'    ConditionState = {z} {b}'.rstrip() + '\n      Model = NONE\n    End\n')
    aus += leer('AWAITING_CONSTRUCTION') + leer('SOLD') + '  End\n'
    if not nacht:
        return aus
    # Zweites Modell nur mit den Lichtern: jeder Zustand bei Tag ist aufgezählt, sonst nimmt das Spiel den ähnlichsten und die Lampen brennen am Tag
    aus += '  Draw = W3DModelDraw ModuleTag_02\n    DefaultConditionState\n      Model = NONE\n    End\n'
    aus += zustaende(lambda b, s, sn, na: f'    ConditionState = {b}{" RUBBLE" if s == 2 else ""}\n      Model = {modell + "_N" if na and s < 2 else "NONE"}\n    End\n' if b else '')
    return aus + leer(BAU) + leer('AWAITING_CONSTRUCTION') + leer('SOLD') + '  End\n'


def tor(auf='AUF', zu='ZU'):
    """Tor einer Fabrik; unter Schäden gelten dieselben Bewegungen"""
    return (('', auf, 'MANUAL', 'START_FRAME_FIRST'), ('DOOR_1_OPENING', auf, 'ONCE', 'START_FRAME_FIRST'), ('DOOR_1_WAITING_OPEN', auf, 'ONCE', 'START_FRAME_LAST'),
            ('DOOR_1_WAITING_TO_CLOSE', auf, 'ONCE', 'START_FRAME_LAST'), ('DOOR_1_CLOSING', zu, 'ONCE', 'START_FRAME_FIRST'))


def hangartore(tore):
    """Tore der Flugzeughallen als eigene Modelle: (Türnummer, ModuleTag, Modell, Bewegung); fast zerstört fehlen sie"""
    aus = ''
    for nr, tag, m, lauf_ in tore:
        aus += f'  Draw = W3DModelDraw ModuleTag_{tag}\n    OkToChangeModelColor = Yes\n'
        for bed, art, flagge in (('', None, None), (f'DOOR_{nr}_OPENING', 'ONCE', 'START_FRAME_FIRST'), (f'DOOR_{nr}_WAITING_OPEN', 'MANUAL', 'START_FRAME_LAST'), (f'DOOR_{nr}_WAITING_TO_CLOSE', 'MANUAL', 'START_FRAME_LAST'),
                                 (f'DOOR_{nr}_CLOSING', 'ONCE_BACKWARDS', 'START_FRAME_LAST')):
            aus += zustaende(lambda b, s, sn, _: f'    ConditionState = {(bed + " " + b).strip() or "NONE"}{" RUBBLE" if s == 2 else ""}\n      Model = {"NONE" if s == 2 else m + ("_" + "D" * (s == 1) + "S" * sn if s or sn else "")}\n'
                             + (lauf(f'{lauf_}.{lauf_}', art, flagge) if art and s < 2 else '') + '    End\n')
        for z in ('AWAITING_CONSTRUCTION', 'SOLD', BAU):
            aus += zustaende(lambda b, *_: f'    ConditionState = {z} {b}'.rstrip() + '\n      Model = NONE\n    End\n')
        aus += '  End\n'
    return aus


class General:
    """n Namensanfang, seite Side, vorbild General des Originals (Steuerleiste, Ansagen, Verstärkung), pakete {Paket: (Symbolnamen, Höhe des Blatts, Abstand der Reihen)}"""

    def __init__(self, n, seite, vorbild, bild, pakete, wappen):
        self.n, self.seite, self.vorbild, self.bild, self.pakete, self.wappen = n, seite, vorbild, bild, pakete, wappen
        self.symbole = {s for p in pakete.values() for s in p[0]}

    def symbol(self, name):
        if name not in self.symbole:
            fehler(f'kein Knopfbild {name}')
        return f'{self.bild}Symbol{name}'

    def bilder(self):
        aus = ''
        for paket, (namen, hoehe, reihe) in self.pakete.items():
            for i, s in enumerate(namen):
                x, y = i % 8 * 256, i // 8 * reihe
                aus += (f'MappedImage {self.symbol(s)}\n  Texture = {paket}SYMB.tga\n  TextureWidth = 2048\n  TextureHeight = {hoehe}\n'
                        f'  Coords = Left:{x} Top:{y} Right:{x + 256} Bottom:{y + 204}\n  Status = NONE\nEnd\n\n')
        return aus

    def braucht(self, namen, wissenschaft=None):
        if not namen and not wissenschaft:
            return ''
        return ('  Prerequisites\n' + ''.join('    Object = ' + ' '.join(self.n + x for x in n.split()) + '\n' for n in namen)
                + (f'    Science = {wissenschaft}\n' if wissenschaft else '') + '  End\n')

    def kopf(self, name, zeichnung, preis, zeit, sicht, voraus, nur_eine=False, auf=()):
        mg.GERADE[0] = name
        return (f'Object {self.n}{name}\n  SelectPortrait = {self.symbol(name)}\n  ButtonImage = {self.symbol(name)}\n' + ''.join(f'  UpgradeCameo{i} = {u}\n' for i, u in enumerate(auf, 1))
                + zeichnung + f'  DisplayName = OBJECT:{self.n}{name}\n  Side = {self.seite}\n  BuildCost = {preis}\n  BuildTime = {zeit}.0\n'
                + ('  MaxSimultaneousOfType = 1\n' if nur_eine else '') + f'  VisionRange = {sicht}\n' + voraus + f'  CommandSet = {self.n}{name}Set\n')

    # ------------------------------------------------------------ Fahrzeuge
    def fahrzeug(self, ini, name, zeichnung, preis, zeit, leben, masse, stimme, loco, waffen='', ki='', module='', arten='', sicht=175, voraus='', panzer='TankArmor', walze=1, slots=3,
                 ueber=False, auf=(), schwer=False, knall=None, zuerst='', erfahrung=None):
        s = self.kopf(name, zeichnung, preis, zeit, sicht, voraus, ueber, auf)
        s += f'  EditorSorting = VEHICLE\n  TransportSlotCount = {0 if ueber else slots}\n  ShroudClearingRange = {max(sicht, 300)}\n{waffen}'
        s += f'  ArmorSet\n    Conditions = None\n    Armor = {panzer}\n    DamageFX = {"TruckDamageFX" if panzer == "TruckArmor" else "TankDamageFX"}\n  End\n'
        s += f'  CrusherLevel = {walze}\n  CrushableLevel = {walze}\n'
        wert = erfahrung or (50 if leben < 300 else 100 if leben < 900 else 400)
        s += f'  IsTrainable = {"Yes" if waffen else "No"}\n  ExperienceValue = {wert} {wert} {wert * 3 // 2} {wert * 2}\n  ExperienceRequired = 0 {wert * 2} {wert * 4} {wert * 8}\n'
        s += ton(ini, stimme)
        kann = 'CAN_ATTACK ' + ('' if 'BOGEN' in arten else 'ATTACK_NEEDS_LINE_OF_SIGHT ') if waffen else ''
        s += f'  RadarPriority = UNIT\n  KindOf = PRELOAD SELECTABLE {kann}CAN_CAST_REFLECTIONS VEHICLE SCORE {"HUGE_VEHICLE " if ueber else ""}{arten.replace("BOGEN", "")}'.rstrip() + '\n'
        s += f'  Body = ActiveBody ModuleTag_02\n    MaxHealth = {leben}.0\n    InitialHealth = {leben}.0\n    SubdualDamageCap = {leben * 2}\n    SubdualDamageHealRate = 500\n    SubdualDamageHealAmount = 50\n  End\n'
        s += ki or modul('AIUpdateInterface', '03', AutoAcquireEnemiesWhenIdle='Yes' if waffen else 'No')
        s += f'  Locomotor = SET_NORMAL {loco}\n' + modul('PhysicsBehavior', '04', Mass='150.0' if ueber else '50.0')
        fx = knall or ('FX_OverlordExplosionOneFinal' if ueber else 'FX_BattleMasterExplosionOneFinal' if panzer == 'TankArmor' else 'FX_SupplyTruckExplosionOneFinal')
        if ueber:
            s += modul('SlowDeathBehavior', '05', 'DeathTypes = ALL', 'DestructionDelay = 2500', 'FX = INITIAL FX_OverlordExplosionOneInitial', f'OCL = FINAL OCL_{self.n}{name}Wrack', f'FX = FINAL {fx}')
        else:
            s += modul('SlowDeathBehavior', '05', 'DeathTypes = ALL -CRUSHED -SPLATTED', 'DestructionDelay = 300', 'DestructionDelayVariance = 100', f'OCL = FINAL OCL_{self.n}{name}Wrack', f'FX = FINAL {fx}')
            s += modul('FXListDie', '06', DeathTypes='NONE +CRUSHED +SPLATTED', DeathFX='FX_CarCrush') + modul('DestroyDie', '07', DeathTypes='NONE +CRUSHED +SPLATTED')
        s += modul('FlammableUpdate', '08', AflameDuration=5000, AflameDamageAmount=3, AflameDamageDelay=500)
        s += modul('TransitionDamageFX', '09', 'ReallyDamagedParticleSystem1 = Bone:SMOKE RandomBone:Yes PSys:SmallLightSmokeColumn', 'ReallyDamagedFXList1 = Loc: X:0 Y:0 Z:0 FXList:FX_BattleMasterDamageTransition')
        s += module
        x, y, h = masse
        return s + (f'  Geometry = BOX\n  GeometryMajorRadius = {x:.1f}\n  GeometryMinorRadius = {y:.1f}\n  GeometryHeight = {h:.1f}\n  GeometryIsSmall = {"No" if ueber or schwer else "Yes"}\n'
                    f'  Shadow = SHADOW_VOLUME\n  ShadowSizeX = {89 if ueber else 45}\nEnd\n\n')

    def wracks(self, modelle):
        """{Name: Modell}: das liegende Wrack für Spiele ohne Schrottbaron und der Eintrag, der es hinlegt"""
        objekte = listen = ''
        for name, m in modelle.items():
            objekte += (f'Object {self.n}{name}Wrack\n  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n    DefaultConditionState\n      Model = {m}_W\n      ParticleSysBone = None SmolderingSmoke\n    End\n  End\n'
                        '  EditorSorting = DEBRIS\n  KindOf = NO_COLLIDE HULK\n' + modul('PhysicsBehavior', '02', Mass='100.0', AllowBouncing='Yes', KillWhenRestingOnGround='Yes')
                        + modul('LifetimeUpdate', '03', MinLifetime=1500, MaxLifetime=1600) + modul('SlowDeathBehavior', '04', SinkDelay=1500, SinkRate=2, DestructionDelay=8000) + '  Shadow = SHADOW_VOLUME\nEnd\n\n')
            listen += (f'ObjectCreationList OCL_{self.n}{name}Wrack\n  CreateObject\n    ObjectNames = {self.n}{name}Wrack\n    Offset = X:0 Y:0 Z:0\n    Count = 1\n    Disposition = SEND_IT_FLYING\n    DispositionIntensity = 0.1\n  End\n'
                       '  CreateDebris\n    ModelNames = AVScrap2 AVScrap3 AVScrap4 AVScrap5\n    Offset = X:0 Y:0 Z:8\n    Count = 4\n    Mass = 5.0\n    Disposition = SEND_IT_FLYING\n    DispositionIntensity = 1.0\n    BounceSound = VehicleDebris\n  End\nEnd\n\n')
        return objekte, listen

    # ------------------------------------------------------------ Gebäude
    def gebaeude(self, name, zeichnung, preis, zeit, leben, masse, arten, module='', strom=0, voraus='', waffen='', sicht=200, stimme='', panzer='StructureArmor', winkel=-45, tod='Medium', nur_eine=False, zylinder=False,
                 breite=0, menge=''):
        s = self.kopf(name, zeichnung, preis, zeit, sicht, voraus, nur_eine)
        s += menge + f'  PlacementViewAngle = {winkel}\n  EditorSorting = STRUCTURE\n  EnergyProduction = {strom}\n  ShroudClearingRange = {sicht}\n{waffen}'
        s += f'  ArmorSet\n    Conditions = None\n    Armor = {panzer}\n    DamageFX = StructureDamageFXNoShake\n  End\n  ExperienceValue = 200 200 200 200\n'
        s += (f'  VoiceSelect = {stimme}\n' if stimme else '') + '  SoundOnDamaged = BuildingDamagedStateLight\n  SoundOnReallyDamaged = BuildingDestroy\n  UnitSpecificSounds\n    UnderConstruction = UnderConstructionLoop\n  End\n'
        s += f'  RadarPriority = STRUCTURE\n  KindOf = PRELOAD STRUCTURE SELECTABLE IMMOBILE {arten}\n'
        s += f'  Body = StructureBody ModuleTag_05\n    MaxHealth = {leben}.0\n    InitialHealth = {leben}.0\n    SubdualDamageCap = {leben + 200}\n    SubdualDamageHealRate = 500\n    SubdualDamageHealAmount = 100\n  End\n'
        if 'Behavior = ProductionUpdate' not in module:
            s += modul('ProductionUpdate', '06')
        s += modul('DestroyDie', '07') + modul('CreateObjectDie', '08', CreationList='OCL_SmallStructureDebris' if tod in ('Small', 'Tiny') else 'OCL_LargeStructureDebris') + modul('FXListDie', '09', DeathFX=f'FX_Structure{tod}Death')
        s += modul('FlammableUpdate', '10', AflameDuration=5000, AflameDamageAmount=5, AflameDamageDelay=500)
        t = tod if tod in ('Tiny', 'Small', 'Medium') else 'Medium'
        s += modul('TransitionDamageFX', '11', f'DamagedParticleSystem1 = Bone:None RandomBone:No PSys:StructureTransition{t}Smoke', *(f'ReallyDamagedParticleSystem{i} = Bone:None RandomBone:No PSys:StructureTransition{t}{p}'
                                                                                                                              for i, p in enumerate(('Smoke', 'Explosion', 'Shockwave'), 1)))
        x, y, h = masse
        s += module + (f'  Geometry = CYLINDER\n  GeometryMajorRadius = {x:.1f}\n' if zylinder else f'  Geometry = BOX\n  GeometryMajorRadius = {x:.1f}\n  GeometryMinorRadius = {y:.1f}\n')
        return s + f'  GeometryHeight = {h:.1f}\n  GeometryIsSmall = No\n' + (f'  FactoryExitWidth = {breite}\n' if breite else '') + '  Shadow = SHADOW_VOLUME\n  BuildCompletion = PLACED_BY_PLAYER\nEnd\n\n'

    # ------------------------------------------------------------ Soldaten
    def soldat(self, ini, name, von, modelle, preis, zeit, leben, voraus, waffen, module='', ohne='', gross=1.2, sicht=175, held=False, bild=None, mehr=None, arten_weg='', arten_dazu='', auf=()):
        """von: Einheit mit demselben Skelett (Bewegungen, Tode); modelle {Original-Modell: unseres}; ohne: Module, die wegfallen; bild(Draw) ändert das Zeichenmodul"""
        mg.GERADE[0] = name
        s = original(ini, 'Object', von)
        s = ersetze(s, r'^Object[ \t]+[^\n]*', f'Object {self.n}{name}\n  Scale = {gross}')
        s = re.sub(r'^  (?:UpgradeCameo\d|SoundStealth\w+|MaxSimultaneousOfType)\s*=[^\n]*\n', '', s, flags=re.M)
        s = ohne_block(ohne_block(s, r'WeaponSet\b'), r'Prerequisites\b')
        z = bloecke(s, r'Draw\b')
        if len(z) != 1:
            fehler(f'{von}: {len(z)} Zeichenmodule')
        neu = z[0]
        for alt, m in modelle.items():
            neu, k = re.subn(rf'(?i)^(\s*Model\s*=\s*){alt}[ \t]*$', rf'\g<1>{m}', neu, flags=re.M)
            if not k:
                fehler(f'Modell {alt} kommt nicht vor')
        rest = [m for m in re.findall(r'^\s*Model\s*=\s*(\S+)', neu, re.M) if m not in modelle.values()]
        if rest:
            fehler(f'fremde Modelle: {rest}')
        s = s.replace(z[0], bild(neu) if bild else neu)
        kopf = waffen + ('  MaxSimultaneousOfType = 1\n' if held else '') + ''.join(f'  UpgradeCameo{i} = {u}\n' for i, u in enumerate(auf, 1)) + voraus
        s = ersetze(s, r'^  DisplayName\b', lambda m: kopf + m[0])
        for f in ('SelectPortrait', 'ButtonImage', 'ShroudClearingRange', 'CrushableLevel', 'BuildCost', 'BuildTime'):
            s = s if re.search(rf'^  {f}\s*=', s, re.M) else ersetze(s, r'^  DisplayName\b', lambda m: f'  {f} = x\n' + m[0])
        for f, w in (('SelectPortrait', self.symbol(name)), ('ButtonImage', self.symbol(name)), ('DisplayName', f'OBJECT:{self.n}{name}'), ('Side', self.seite), ('BuildCost', preis), ('BuildTime', f'{zeit}.0'),
                     ('VisionRange', sicht), ('ShroudClearingRange', max(300, sicht)), ('MaxHealth', f'{leben}.0'), ('InitialHealth', f'{leben}.0')):
            s = setze(s, f, w)
        s = re.sub(r'^  CommandSet\s*=[^\n]*\n', '', s, flags=re.M)
        s = ersetze(s, r'^(  BuildCost[^\n]*\n)', rf'\g<1>  CommandSet = {self.n}{name}Set' + '\n')
        s = ohne_block(s, r'Behavior\s*=\s*(?:HordeUpdate|CommandSetUpgrade|VeterancyGainCreate|WeaponBonusUpgrade|WeaponSetUpgrade|CommandButtonHuntUpdate|StealthUpdate|StealthUpgrade|ExperienceScalarUpgrade|SalvageCrateCollide'
                          + (f'|{ohne}' if ohne else '') + r')\b')
        for w in ['SALVAGER', *arten_weg.split()]:
            s = re.sub(rf'^(  KindOf\s*=[^\n]*?)[ \t]+{w}\b', r'\1', s, flags=re.M)
        if held:
            s = s if re.search(r'^  KindOf\s*=.*\bHERO\b', s, re.M) else ersetze(s, r'^(  KindOf\s*=\s*PRELOAD)', r'\1 HERO')
            s = setze(s, 'CrushableLevel', 2)
        if arten_dazu:
            s = ersetze(s, r'^(  KindOf\s*=[^\n]*?)[ \t]*$', rf'\1 {arten_dazu}')
        s = dran(s, module) if module else s
        return (mehr(s) if mehr else s) + '\n\n'

    # ------------------------------------------------------------ Knöpfe
    def eigen(self, k):
        return k if k.startswith('Command_') else f'Command_{self.n}{k.lstrip("@")}'

    def leiste(self, name, plaetze, lang=False):
        return f'CommandSet {self.n}{name}Set\n' + ('  ExtraSlots = Yes\n' if lang else '') + ''.join(f'  {p} = {self.eigen(k)}\n' for p, k in sorted(plaetze.items())) + 'End\n\n'

    def knopf(self, name, befehl, bild, rahmen='ACTION', **w):
        return felder('CommandButton', f'Command_{self.n}{name}', Command=befehl, **w, TextLabel=f'CONTROLBAR:{self.n}{name}', ButtonImage=self.symbol(bild), ButtonBorderType=rahmen, DescriptLabel=f'CONTROLBAR:ToolTip{self.n}{name}')

    def bauknoepfe(self, einheiten, gebaeude):
        return ''.join(self.knopf(n, b, n, 'BUILD', Object=self.n + n) for namen, b in ((einheiten, 'UNIT_BUILD'), (gebaeude, 'DOZER_CONSTRUCT')) for n in namen)

    def kraftknopf(self, name, kraft, bild, kreis=None, wissenschaft=None, leiste=False, optionen=''):
        """Fähigkeit; kreis: Mauszeiger, sonst ohne Ziel; leiste: dazu der Knopf in der Kurzwahl"""
        o = ' '.join(x for x in ('NEED_SPECIAL_POWER_SCIENCE' if wissenschaft else '', 'NEED_TARGET_POS CONTEXTMODE_COMMAND' if kreis else '', optionen) if x)
        w = dict(SpecialPower=kraft, **({'Options': o} if o else {}), **({'Science': wissenschaft} if wissenschaft else {}), **({'RadiusCursorType': kreis, 'InvalidCursorName': 'GenericInvalid'} if kreis else {}))
        aus = self.knopf(name, 'SPECIAL_POWER', bild, **w)
        if leiste:
            aus += self.knopf(name, 'SPECIAL_POWER_FROM_SHORTCUT', bild, **w).replace(f'Command_{self.n}{name}\n', f'Command_{self.n}{name}Leiste\n', 1)
        return aus

    def raenge(self, raenge):
        """{Rang: {Platz: (Wissenschaft, Bild)}} -> Knöpfe und Leisten des Rangfensters"""
        knoepfe = ''.join(felder('CommandButton', f'Command_{self.n}Kauf{s}', Command='PURCHASE_SCIENCE', Science=self.science(s), ButtonImage=self.symbol(b), ButtonBorderType='UPGRADE')
                          for p in raenge.values() for s, b in p.values())
        return knoepfe, ''.join(self.leiste(r, {p: f'@Kauf{s}' for p, (s, _) in plaetze.items()}) for r, plaetze in raenge.items())

    def science(self, name):
        return f'SCIENCE_{self.n}{name}'

    def wissenschaft(self, name, rang, volk, kosten=1):
        """rang 0: nicht zu kaufen, wird vom Spiel vergeben"""
        return felder('Science', self.science(name), PrerequisiteSciences=f'SCIENCE_{volk} SCIENCE_Rank{rang}' if rang else 'None', SciencePurchasePointCost=kosten if rang else 0, IsGrantable='Yes',
                      DisplayName=f'SCIENCE:{self.n}{name}', Description=f'CONTROLBAR:ToolTip{self.n}{name}')

    def kraft(self, name, art, laden, **w):
        return felder('SpecialPower', self.n + name, Enum=art, ReloadTime=laden, **{'PublicTimer': 'No', **w})

    # ------------------------------------------------------------ Auswahl
    def spieler(self, ini, farbe, zentrale, arbeiter, kurzwahl, mehr=''):
        mg.GERADE[0] = 'Auswahl'
        s = original(ini, 'PlayerTemplate', 'Faction' + self.vorbild)
        s = ersetze(s, r'^PlayerTemplate[ \t]+\S+', f'PlayerTemplate Faction{self.seite}')
        for f, w in (('Side', self.seite), ('PreferredColor', farbe), *((f'PurchaseScienceCommandSetRank{r}', f'{self.n}Rank{r}Set') for r in (1, 3, 8)), ('SpecialPowerShortcutCommandSet', f'{self.n}KurzwahlSet'),
                     ('DisplayName', f'INI:Faction{self.seite}'), ('StartingBuilding', self.n + zentrale), ('StartingUnit0', self.n + arbeiter), *((f, self.wappen) for f in ('GeneralImage', 'SideIconImage', 'EnabledImage',
                     'MedallionRegular', 'MedallionHilite', 'MedallionSelect')), ('ArmyTooltip', f'TOOLTIP:{self.n}'), ('Features', f'GUI:{self.n}Merkmale')):
            s = setze(s, f, w)
        if kurzwahl > int(re.search(r'SpecialPowerShortcutButtonCount\s*=\s*(\d+)', s)[1]):
            fehler('Kurzwahl zu lang')
        return dran(s, '  ComputerCanPlay = No\n' + mehr)

    def steuerleiste(self, ini):
        s = original(ini, 'ControlBarScheme', self.vorbild + '8x6')
        s = ersetze(s, r'^ControlBarScheme[ \t]+\S+', f'ControlBarScheme {self.seite}8x6')
        return ersetze(s, r'^([ \t]*Side[ \t]+)\S+[ \t]*$', rf'\g<1>{self.seite}')

    def ansagen(self, text):
        v = self.vorbild
        aus, n = re.subn(rf'^([ \t]*)SideSounds[^\n]*\n[ \t]*Side[ \t]*=[ \t]*{v}\b[^\n]*\n(?:.*\n)*?\1End[^\n]*\n', lambda m: m[0] + '\n' + m[0].replace(v, self.seite), text, flags=re.M)
        return aus if n == text.count(v) else fehler(f'Eva.ini: {n} von {text.count(v)} Ansagen')

    def verstaerkung(self, text):
        return ersetze(text, rf'^([ \t]*FactionOCL[ \t]*=[ \t]*Faction:){self.vorbild}\b[^\n]*\n', lambda m: m[0] + f'{m[1]}{self.seite} OCL:OCL_{self.n}Verstaerkung\n')

    def wappenbild(self):
        import pngtga
        with open(os.path.join(HIER, 'Wappen', self.wappen + '.png'), 'rb') as f:
            b, h, zeilen = pngtga.read_png(f.read())
        if (b, h) != (256, 256):
            fehler(f'{self.wappen}.png ist nicht 256x256')
        return pngtga.tga(b, h, zeilen), felder('MappedImage', self.wappen, Texture=self.wappen + '.tga', TextureWidth=256, TextureHeight=256, Coords='Left:0 Top:0 Right:256 Bottom:256', Status='MIPMAPPED')

    # ------------------------------------------------------------ Prüfen und Abgeben
    def pruefe(self, neu, dateien, ini, textdatei):
        """Das Spiel übergeht unbekannte Namen stumm. Darum: jeder eigene Name und jeder Text muss da sein, jede Leiste nur bekannte Knöpfe haben."""
        mg.GERADE[0] = 'Prüfung'
        alles = '\n'.join(neu.values())
        da = set(re.findall(r'^\s?(?:Object|ObjectReskin|Weapon|Armor|Locomotor|CommandButton|CommandSet|ObjectCreationList|Science|SpecialPower|Upgrade|ParticleSystem|FXList|MappedImage|AudioEvent)[ \t]+(\S+)',
                            '\n'.join([alles, *(t for t in dateien.values() if isinstance(t, str)), *ini.values()]), re.M))
        k = re.findall(r'^((?:Object|Weapon|CommandButton|CommandSet|ObjectCreationList|FXList|ParticleSystem)[ \t]+\S+)', alles, re.M)
        doppelt = [n for n in set(k) if k.count(n) > 1]
        fehlt = [f'doppelt: {n}' for n in doppelt]
        for zeile in re.findall(r'^[^=\n]*=[^\n]*', alles, re.M):
            f, wert = (t.strip() for t in zeile.split('=', 1))
            if re.match(r'^\d+$', f) and wert not in da:
                fehlt.append(f'Knopf {wert}')
            if f in ('Weapon', 'DeathWeapon', 'ImpactWeapon') and wert.split()[-1].upper() != 'NONE' and wert.split()[-1] not in da:
                fehlt.append(f'Waffe {wert}')
            fehlt += [f'{f}: {w}' for w in re.findall(r'(?<![\w:])(?:OCL_)?Judgement\w+', wert) if w not in da and not (w + '.tga') in wert]
        with open(os.path.join(HIER, 'Texte', textdatei), encoding='utf-8') as f:
            texte = {z.split('=', 1)[0].strip() for z in f if '=' in z and not z.startswith('#')}
        fehlt += [f'Text {t}' for t in sorted({*re.findall(rf'\b(?:OBJECT|CONTROLBAR|TOOLTIP|GUI|INI|SCIENCE|UPGRADE):\w*(?:{self.n}|{self.seite})\w*', alles), f'SIDE:{self.seite}'} - texte)]
        if fehlt:
            fehler(f'{len(set(fehlt))} fehlen: ' + ', '.join(sorted(set(fehlt))))

    def abgeben(self, neu, dateien, ini, name):
        neu = {**neu, 'ControlBarScheme': self.steuerleiste(ini)}
        self.pruefe({**neu, 'Bilder': self.bilder()}, dateien, ini, name + '.txt')
        kopf = f'; Erzeugt von GameData/Judgement/{name.lower()}.py. Hier nichts ändern.\n\n'
        aus = {f'Data\\INI\\{o}\\Judgement{name}.ini': kopf + t for o, t in neu.items()}
        tga, eintrag = self.wappenbild()
        aus[f'Art\\Textures\\{self.wappen}.tga'] = tga
        aus[f'Data\\INI\\MappedImages\\HandCreated\\Judgement{name}.ini'] = kopf + self.bilder() + eintrag
        for datei, wie in (('Data\\INI\\Eva.ini', self.ansagen), ('Data\\INI\\Object\\TechBuildings.ini', self.verstaerkung)):
            n = next(k for k in ini if k.lower() == datei.lower())
            aus[n] = wie(dateien.get(n, ini[n]))
        return aus


def waffe(name, schaden, weite, art, tod='NORMAL', radius=0.0, takt=1000, magazin=0, laden=0, **w):
    """Sofort treffende Waffe; mit ProjectileObject und WeaponSpeed eine mit Geschoss"""
    fest = dict(PrimaryDamage=f'{schaden:.1f}', PrimaryDamageRadius=f'{radius:.1f}', AttackRange=f'{weite:.1f}', DamageType=art, DeathType=tod, WeaponSpeed='999999.0', RadiusDamageAffects='ENEMIES NEUTRALS' if radius else ALLE,
                DelayBetweenShots=takt, ClipSize=magazin, ClipReloadTime=laden)
    return felder('Weapon', name, **{**fest, **w})


def fahrwerk(ini, von, name, tempo, dreh, **w):
    s = original(ini, 'Locomotor', von)
    s = ersetze(s, r'^Locomotor[ \t]+\S+', f'Locomotor {name}')
    for f, v in (('Speed', tempo), ('SpeedDamaged', int(tempo * .8)), ('TurnRate', dreh), ('TurnRateDamaged', dreh), *w.items()):
        s = setze(s, f, v)
    return s + '\n\n'


def geschoss(name, modell, module, teilchen='', gross=1.0, arten='PROJECTILE'):
    return (f'Object {name}\n  Scale = {gross}\n  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n    DefaultConditionState\n      Model = {modell}\n' + ''.join(f'      ParticleSysBone = None {t}\n' for t in teilchen.split())
            + f'    End\n  End\n  EditorSorting = SYSTEM\n  VisionRange = 0.0\n  ArmorSet\n    Conditions = None\n    Armor = ProjectileArmor\n    DamageFX = None\n  End\n  KindOf = {arten}\n'
            '  Body = ActiveBody ModuleTag_02\n    MaxHealth = 100.0\n    InitialHealth = 100.0\n  End\n' + modul('DestroyDie', '03') + modul('PhysicsBehavior', '04', Mass='1.0') + module
            + '  Geometry = SPHERE\n  GeometryIsSmall = Yes\n  GeometryMajorRadius = 2.0\nEnd\n\n')


def dinge(name, module, zeichnung='', ton=''):
    """Unsichtbarer Helfer: wirkt an einem Ort und verschwindet"""
    return (f'Object {name}\n' + (f'  Draw = W3DModelDraw ModuleTag_01\n    DefaultConditionState\n{zeichnung}    End\n  End\n' if zeichnung else '') + (f'  SoundAmbient = {ton}\n' if ton else '')
            + '  EditorSorting = SYSTEM\n  KindOf = NO_COLLIDE UNATTACKABLE IMMOBILE\n  Body = ImmortalBody ModuleTag_02\n    MaxHealth = 100.0\n    InitialHealth = 100.0\n  End\n' + module
            + '  Geometry = CYLINDER\n  GeometryMajorRadius = 10.0\n  GeometryMinorRadius = 10.0\n  GeometryHeight = 10.0\n  GeometryIsSmall = Yes\nEnd\n\n')


def fx(name, *teile):
    """teile: (Art, {Feld: Wert})"""
    return f'FXList {name}\n' + ''.join(f'  {a}\n' + ''.join(f'    {k} = {v}\n' for k, v in w.items()) + '  End\n' for a, w in teile) + 'End\n\n'


def zweitschuss(z):
    """Die zweite Waffe benutzt Mündung und Bewegungen des gewöhnlichen Schusses"""
    aus = []
    for zeile in z.split('\n'):
        aus.append(zeile)
        if re.match(r'\s*(?:WeaponFireFXBone|WeaponMuzzleFlash)\s*=\s*PRIMARY', zeile):
            aus.append(zeile.replace('PRIMARY', 'SECONDARY'))
    z, neu = '\n'.join(aus), []
    for b in re.split(r'(?m)(?=^\s*(?:Default)?ConditionState\b)', z):
        m = re.match(r'\s*ConditionState\s*=\s*([^\n;]*_A\b[^\n;]*)', b)
        if m and '_B' not in m[1]:
            b = re.sub(r'(?m)^([ \t]*End[ \t]*)$', lambda e: e[1] + '\n    AliasConditionState = ' + re.sub(r'_A\b', '_B', m[1].strip()), b, count=1)
        neu.append(b)
    return ''.join(neu)
