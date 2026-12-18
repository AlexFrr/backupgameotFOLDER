# ===================== Süd-Erweiterung (v7) =====================
# wird von map_builder.py per exec() eingebunden (gleicher Namensraum)
NOTREE = []
BORDERABLE.update({351, 354, 407, 3153})
R = lambda x0, y0, x1, y1: (X0 + x0, Y0 + y0, X0 + x1, Y0 + y1)
PX = lambda x: X0 + x
PY = lambda y: Y0 + y
def prop(x, y, sid):  # Möbel, in das sich Prop-Hunt-Spieler verwandeln können
    t = M.setdefault((x, y), []); t.append(sid); EXTRA[(x, y, len(t) - 1)] = {'fix': 1, 'prop': 1}
def sign(x, y, text, sid=1438): add(x, y, sid, text)

# ---------------- Casino (Kniffel, Schiffe versenken, Poker) ----------------
CA = R(4, 76, 34, 99); NOTREE.append(CA)
fill(*CA, 9067)
wall_rect(*CA, 'brick wall')
DOORS[(CA[2], PY(88))] = 'door'
for x in range(CA[0] + 3, CA[2] - 1, 4): DOORS[(x, CA[1])] = 'window'; DOORS[(x, CA[3])] = 'window'
for y in range(CA[2] + 1, PX(38)): pass
for x in range(CA[2] + 1, PX(38)): ground(x, PY(88), 724); ground(x, PY(89), 724)
card_table('kniffel', PX(9), PY(81), list(range(1794, 1803)))
card_table('battleship', PX(9), PY(92), list(range(5569, 5578)))
card_table('poker', PX(23), PY(81), GREEN)
# Bar + Deko
for x in range(PX(20), PX(29)): add(x, PY(97), 1617)
for x in (PX(20), PX(24), PX(28)): add(x, PY(98), 1778)
for (x, y) in [(CA[0] + 1, CA[1] + 1), (CA[2] - 1, CA[1] + 1), (CA[0] + 1, CA[3] - 1)]: add(x, y, 2101)
add(PX(15), PY(77) + 1, 1444, 'The Casino – Kniffel, Battleship, Poker, Skip-Bo & Phase 10. Right-click a table to sit down.')
card_table('skipbo', PX(19), PY(90), list(range(5569, 5578)))
card_table('phase10', PX(27), PY(90), BROWN)
L['casino'] = CA

# ---------------- Quiz-Halle ----------------
QH = R(46, 76, 70, 99); NOTREE.append(QH)
fill(*QH, 406)
wall_rect(*QH, 'marble wall')
DOORS[(QH[0], PY(88))] = 'door'
for x in range(PX(43), QH[0]): ground(x, PY(88), 724); ground(x, PY(89), 724)
for x in range(QH[0] + 3, QH[2] - 1, 4): DOORS[(x, QH[1])] = 'window'
QF = {}
for k, (fx_, fy_, ids) in enumerate([(50, 84, list(range(1794, 1803))), (59, 84, list(range(5569, 5578))), (50, 91, GREEN), (59, 91, BROWN)]):
    r = (PX(fx_), PY(fy_), PX(fx_ + 5), PY(fy_ + 4)); carpet(*r, ids)
    QF['ABCD'[k]] = list(r)
    add(r[0] - 1 if k % 2 == 0 else r[2] + 1, r[1] + 2, 1438, 'Field ' + 'ABCD'[k])
add(PX(58), PY(78), 1444, 'The Quizmaster')
for x in range(PX(52), PX(64)): add(x, PY(80), 1617)  # Pult
for x in (PX(49), PX(67)): add(x, PY(78), 2101)
L['quiz'] = {'room': list(QH), 'fields': QF, 'master': [PX(58), PY(78)], 'spawn': [PX(56), PY(82)], 'lever': [PX(48), PY(78)]}

# ---------------- Angelteich ----------------
PO = R(73, 76, 97, 99); NOTREE.append(PO)
WATER = [4608] * 6 + list(range(4609, 4620))
cx, cy, rx, ry = PX(85), PY(87), 10.5, 8.5
water = set()
for y in range(PO[1], PO[3] + 1):
    for x in range(PO[0], PO[2] + 1):
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1: ground(x, y, random.choice(WATER)); water.add((x, y))
# Steg
for y in range(PY(91), PY(98)):
    ground(PX(85), y, 1284); water.discard((PX(85), y))
for y in range(PY(94), PY(97)):
    ground(PX(84), y, 1284); ground(PX(86), y, 1284); water.discard((PX(84), y)); water.discard((PX(86), y))
SEA = {'n': 4644, 'e': 4645, 's': 4646, 'w': 4647, 'cnw': 4652, 'cne': 4653, 'csw': 4654, 'cse': 4655, 'dnw': 4648, 'dne': 4649, 'dsw': 4650, 'dse': 4651}
def sea_borders():
    W_ = lambda x, y: (x, y) in water
    for y in range(PO[1] - 1, PO[3] + 2):
        for x in range(PO[0] - 1, PO[2] + 2):
            if W_(x, y) or (x, y) not in M: continue
            n, s, e, w = W_(x, y - 1), W_(x, y + 1), W_(x + 1, y), W_(x - 1, y)
            nw, ne, sw, se = W_(x - 1, y - 1), W_(x + 1, y - 1), W_(x - 1, y + 1), W_(x + 1, y + 1)
            p = []
            if n and w: p.append('dnw')
            if n and e: p.append('dne')
            if s and w: p.append('dsw')
            if s and e: p.append('dse')
            if n and not (w or e): p.append('n')
            if s and not (w or e): p.append('s')
            if e and not (n or s): p.append('e')
            if w and not (n or s): p.append('w')
            if nw and not n and not w: p.append('cnw')
            if ne and not n and not e: p.append('cne')
            if sw and not s and not w: p.append('csw')
            if se and not s and not e: p.append('cse')
            t = M[(x, y)]
            for q in p: t.insert(1, SEA[q])
sea_borders()
for (x, y) in [(PX(76), PY(97)), (PX(94), PY(97)), (PX(75), PY(79))]: add(x, y, 1662)
add(PX(82), PY(98), 1770); add(PX(88), PY(98), 2005)
sign(PX(80), PY(98), 'Fishing pond: right-click the water to cast. When it bubbles, right-click again quickly!')
for y in range(PY(90), PY(101)): ground(PX(43), y, 724)
for x in range(PX(43), PX(86)): ground(x, PY(100), 724)
for y in (PY(98), PY(99)): ground(PX(85), y, 724)
L['fishing'] = {'water': sorted({s2c[i] for i in WATER}), 'area': list(PO), 'spawn': [PX(85), PY(97)], 'lever': [PX(79), PY(98)]}

# ---------------- Labyrinth ----------------
MZ = R(4, 102, 36, 129); NOTREE.append(MZ)
fill(*MZ, lambda: random.choice(GRASS))
MA = R(5, 103, 35, 127)  # Labyrinth-Fläche (ungerade Maße), Wände werden zur Laufzeit gebaut
for x in range(MA[2] + 1, PX(38)): ground(x, PY(126), 724)
GW = {k: [s2c[i] for i in v] for k, v in {'h': [3497, 3498], 'v': [3500, 3501], 'c': [3503], 'p': [3496]}.items()}
add(MA[0] + 1, MA[1] + 1, 1746)
L['maze'] = {'area': list(MA), 'start': [PX(36), PY(126)], 'goal': [MA[0] + 1, MA[1] + 1], 'spawn': [PX(37), PY(124)], 'lever': [PX(37), PY(127)], 'walls': GW}
sign(PX(37), PY(123), 'The Maze: pull the lever – the first one to reach the treasure chest wins!')

# ---------------- Rennstrecke + Snake/Tron-Arena ----------------
RC = R(46, 102, 97, 129); NOTREE.append(RC)
O = R(47, 103, 96, 128); I = R(50, 106, 93, 125)
track = set()
for y in range(O[1], O[3] + 1):
    for x in range(O[0], O[2] + 1):
        inner = I[0] <= x <= I[2] and I[1] <= y <= I[3]
        corner = (min(x - O[0], O[2] - x) + min(y - O[1], O[3] - y)) < 2
        if not inner and not corner: ground(x, y, 351); track.add((x, y))
# Start/Ziel-Linie (Süd-Gerade)
SFX = PX(72)
for y in range(I[3] + 1, O[3] + 1): ground(SFX, y, 3153)
# Hindernisse: Schlamm (langsam), Energiefelder (Boost), Fässer
MUD = [(PX(60), PY(104)), (PX(61), PY(104)), (PX(60), PY(105)), (PX(84), PY(127)), (PX(85), PY(127)), (PX(85), PY(126)), (PX(95), PY(112)), (PX(94), PY(112)), (PX(48), PY(118)), (PX(49), PY(118))]
for p in MUD: ground(*p, 354)
BOOST = [(PX(66), PY(105)), (PX(78), PY(103)), (PX(94), PY(119)), (PX(57), PY(127)), (PX(48), PY(110))]
for p in BOOST: add(*p, 1495)
for p in [(PX(70), PY(104)), (PX(88), PY(104)), (PX(95), PY(107)), (PX(77), PY(126)), (PX(63), PY(128)), (PX(47), PY(124)), (PX(49), PY(108))]: add(*p, 1770)
CPS = [[I[0] - 3, I[1] - 3, PX(71), I[1] - 1], [I[2] + 1, I[1], O[2], I[3]], [PX(73), I[3] + 1, O[2], O[3]], [O[0], I[1], I[0] - 1, I[3]]]
for x in range(PX(43), O[0]): ground(x, PY(114), 724)
# Arena
AR = R(54, 109, 89, 122)
fill(AR[0] - 1, AR[1] - 1, AR[2] + 1, AR[3] + 1, 407)
wall_rect(AR[0] - 1, AR[1] - 1, AR[2] + 1, AR[3] + 1, 'metal wall')
for y in range(AR[1], AR[3] + 1):
    for x in range(AR[0], AR[2] + 1):
        if (x + y) % 2: ground(x, y, 406)
DOORS[(PX(72), AR[1] - 1)] = 'gap'
L['race'] = {'track': [O[0], O[1], O[2], O[3]], 'inner': list(I), 'line': [SFX, I[3] + 1, SFX, O[3]], 'cps': CPS, 'grid': [PX(73), I[3] + 1], 'spawn': [PX(73), PY(129)], 'lever': [PX(70), PY(129)],
             'mud': [list(p) for p in MUD], 'boost': [list(p) for p in BOOST]}
L['snake'] = {'area': list(AR), 'spawn': [PX(72), PY(107)], 'lever': [PX(70), PY(107)], 'lever2': [PX(74), PY(107)]}
sign(PX(69), PY(129), 'Race track: 2 laps. Mud slows you down, energy fields give a speed boost.')
sign(PX(75), PY(107), 'Snake arena: pull the lever to start. Arrow keys/WASD steer, do not hit any trail!')

# ---------------- Prop-Hunt-Haus ----------------
PH = R(10, 132, 72, 156); NOTREE.append(PH)
fill(*PH, 9067)
wall_rect(*PH, 'wooden wall')
for x in (PX(30), PX(52)): wall_line(x, PH[1], x, PH[3], 'wooden wall')
wall_line(PH[0], PY(144), PH[2], PY(144), 'wooden wall')
DOORS[(PX(40), PH[1])] = 'door'
for (x, y) in [(PX(30), PY(138)), (PX(30), PY(150)), (PX(52), PY(138)), (PX(52), PY(150)), (PX(20), PY(144)), (PX(41), PY(144)), (PX(62), PY(144))]:
    DOORS[(x, y)] = 'gap'
for x in range(PH[0] + 3, PH[2] - 1, 5):
    if DOORS.get((x, PH[3])) is None and (x, PH[3]) in WALLS: DOORS[(x, PH[3])] = 'window'
# Räume möblieren
rooms = {'living': R(11, 133, 29, 143), 'hall': R(31, 133, 51, 143), 'library': R(53, 133, 71, 143), 'kitchen': R(11, 145, 29, 155), 'bedroom': R(31, 145, 51, 155), 'storage': R(53, 145, 71, 155)}
fill(*rooms['kitchen'], 3153); fill(*rooms['storage'], 351)
SETS = {
    'living': [1658, 1659, 1660, 1661, 1616, 1619, 2101, 2104, 2106, 2080, 2084, 2098, 1728, 2008, 2011, 1650, 1651, 1652, 1653],
    'hall': [1449, 1450, 2101, 2104, 2034, 2008, 1662, 1728, 1736, 2098],
    'library': [1718, 1719, 1720, 1721, 1614, 1619, 1650, 1652, 2098, 2101, 1724, 1728],
    'kitchen': [1770, 1774, 1778, 1771, 1772, 1773, 1739, 1741, 2562, 2005, 1775, 1614, 1652, 2034],
    'bedroom': [1710, 1711, 1714, 1715, 1724, 1725, 1736, 1737, 1740, 2104, 2008, 1658],
    'storage': [1739, 1739, 1741, 1738, 1770, 1774, 1740, 1778, 2005, 2034, 1778],
}
used = set()
for name, r in rooms.items():
    cells = [(x, y) for y in range(r[1] + 1, r[3]) for x in range(r[0] + 1, r[2])]
    random.shuffle(cells); n = 0
    for (x, y) in cells:
        if n >= 24: break
        if any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in DOORS if DOORS[(a, b)] == 'gap') or abs(x - PX(40)) <= 1 and y <= PH[1] + 2: continue
        if (x + y) % 3 == 0 and random.random() < 0.6: continue
        prop(x, y, random.choice(SETS[name])); n += 1
    for x in range(r[0], r[2] + 1):  # Wandseite: Regale/Schränke
        if random.random() < 0.3 and (x, r[1]) not in used and len(M.get((x, r[1]), [])) == 1: prop(x, r[1], random.choice(SETS[name])); used.add((x, r[1]))
carpet(PX(14), PY(136), PX(24), PY(141), list(range(1794, 1803)))
carpet(PX(35), PY(147), PX(46), PY(152), list(range(5569, 5578)))
# Sucher-Käfig (ohne Tür)
CG = R(78, 134, 86, 140); NOTREE.append(CG)
fill(*CG, 3153); wall_rect(*CG, 'stone wall')
for x in (CG[0] + 2, CG[0] + 4, CG[0] + 6): DOORS[(x, CG[1])] = 'window'
add(CG[0] + 2, CG[1] + 2, 1662); add(CG[0] + 5, CG[1] + 3, 1662)
L['prophunt'] = {'house': list(PH), 'rooms': {k: list(v) for k, v in rooms.items()}, 'cage': [CG[0] + 1, CG[1] + 1, CG[2] - 1, CG[3] - 1], 'entry': [PX(40), PY(134)],
                 'spawn': [PX(40), PY(130)], 'lever': [PX(37), PY(130)], 'lobby': [PX(33), PY(126), PX(47), PY(131)]}
sign(PX(43), PY(130), 'Prop Hunt: pull the lever. Hiders turn into furniture (right-click an object in the house), seekers find them!')
for x in range(PX(43), CG[0]): ground(x, PY(131), 724)
# Wegweiser
sign(PX(37), PY(87), 'West: Casino\nEast: Quiz show')
sign(PX(43), PY(101), 'West: Maze\nEast: Race track & Snake arena')

# ---------------- Duell-Garten (Nord-Ost, alter Fußballplatz) ----------------
DG = R(78, 6, 99, 44); NOTREE.append(DG)
DA = R(81, 8, 96, 20)  # Duell-Arena
fill(DA[0] - 1, DA[1] - 1, DA[2] + 1, DA[3] + 1, 231)
wall_rect(DA[0] - 1, DA[1] - 1, DA[2] + 1, DA[3] + 1, 'stone wall')
DOORS[(PX(88), DA[3] + 1)] = 'door'
for (x, y) in [(DA[0] + 1, DA[1] + 1), (DA[2] - 1, DA[1] + 1), (DA[0] + 1, DA[3] - 1), (DA[2] - 1, DA[3] - 1)]: add(x, y, 1515)
for x in range(DA[0] + 3, DA[2] - 2, 3): add(x, DA[1], 2104)
card_table('duel', PX(87), PY(24), list(range(1794, 1803)))
L['duel']['spots'] = [[PX(84), PY(14)], [PX(93), PY(14)]]; L['duel']['arena'] = list(DA); L['duel']['spawn'] = [PX(88), PY(22)]
card_table('hangman', PX(87), PY(34), GREEN)
sign(PX(85), PY(22), 'Tibia Duel: sit at the table (right-click), pick your spell each round. Practice against a bot with "+ Bot".')
sign(PX(85), PY(38), 'Hangman: guess the Tibia word letter by letter!')
card_table('rps', PX(81), PY(40), BROWN)
sign(PX(79), PY(38), 'Rock Paper Scissors: sit down, first to 3 wins. Play against a bot with "+ Bot".')
for y in range(PY(21), PY(51)): ground(PX(90), y, 724)
