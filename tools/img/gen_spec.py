#!/usr/bin/env python3
"""Generates the relabel spec for the GAS English image pass (round 2 here, round 3 in spec_r3.py).
All English wording lives here / in spec_r3.py / in work/img/title_cards.tsv (gen_title_cards.py).
Run: gen_spec.py OUT.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_r3
F = {'cond': ['fonts/RobotoCondensed-VF.ttf', 'Bold'],
     'condI': ['fonts/RobotoCondensed-Italic-VF.ttf', 'Bold'],
     'serif': ['fonts/LiberationSerif-Regular.ttf', None]}
ST = {
 'ink':    {'font': 'cond', 'fill': [64, 64, 64], 'align': 'left', 'size': 12, 'min': 7},
 'inkc':   {'font': 'cond', 'fill': [64, 64, 64], 'align': 'center', 'size': 11, 'min': 7},
 'white_o':{'font': 'cond', 'fill': [255, 255, 255], 'outline': [70, 70, 70], 'ow': 1, 'align': 'center', 'size': 12, 'min': 7},
 'dialog': {'font': 'cond', 'fill': [255, 255, 255], 'shadow': [1, 1, [120, 120, 120]], 'align': 'center', 'size': 16, 'min': 8},
 'white':  {'font': 'cond', 'fill': [255, 255, 255], 'align': 'center', 'size': 11, 'min': 6},
 'bar':    {'font': 'cond', 'fill': [209, 209, 209], 'align': 'center', 'size': 8, 'min': 6},
 'box':    {'font': 'cond', 'fill': [255, 255, 255], 'align': 'center', 'size': 14, 'min': 8},
 'rest':   {'font': 'condI', 'fill': [145, 223, 128], 'outline': [52, 80, 46], 'ow': 1, 'align': 'right', 'size': 11, 'min': 7},
 'stamp':  {'font': 'cond', 'fill': [255, 255, 255], 'outline': [0, 0, 0], 'ow': 2, 'align': 'center', 'size': 20, 'min': 9},
 'ready':  {'font': 'cond', 'fill': [235, 255, 240], 'outline': [40, 110, 60], 'ow': 2, 'align': 'center', 'size': 22, 'min': 10},
 'auto':   {'font': 'cond', 'fill': [235, 255, 250], 'outline': [30, 150, 130], 'ow': 1, 'align': 'center', 'size': 16, 'min': 9},
 'title':  {'font': 'condI', 'fill': [255, 149, 2], 'outline': [40, 22, 2], 'ow': 1, 'align': 'left', 'size': 34, 'min': 16, 'pad': 3, 'dx': 2},
 'fude':   {'font': 'cond', 'fill2': [[252, 252, 252], [120, 120, 120]], 'outline': [18, 18, 18], 'ow': 2, 'align': 'center', 'size': 30, 'min': 10},
 'demo':   {'font': 'cond', 'fill': [255, 255, 255], 'outline': [61, 61, 61], 'ow': 2, 'align': 'center', 'size': 30, 'min': 9},
 'ope':    {'font': 'cond', 'fill': [255, 255, 255], 'outline': [60, 60, 60], 'ow': 1, 'align': 'center', 'size': 17, 'min': 9},
 'cut':    {'font': 'cond', 'fill': [255, 255, 255], 'outline': [70, 70, 70], 'ow': 1, 'align': 'center', 'size': 80, 'min': 12},
 'cutglow':{'font': 'cond', 'fill': [255, 255, 255], 'glow': 3, 'glow_gain': 1.6, 'align': 'center', 'size': 40, 'min': 12},
 'menu':   {'font': 'cond', 'fill': [255, 255, 255], 'align': 'center', 'size': 16, 'min': 9, 'track': 1},
}
IM = []
def add(src, ops, notes=''):
    IM.append({'src': src, 'ops': ops, 'notes': notes})
def op(rect, text, style, clear='transparent', **kw):
    d = {'rect': rect, 'text': text, 'style': style, 'clear': clear}; d.update(kw); return d
STATS = ['STA', 'SHT', 'MEL', 'ACC', 'DEF', 'REA', 'AGI', 'SKL', 'SEN', 'SP']   # \u4f53\u529b \u5c04\u6483 \u683c\u95d8 \u547d\u4e2d \u9632\u5fa1 \u53cd\u5fdc \u654f\u6377 \u6280\u91cf \u611f\u77e5 SP
# ---------------- P0
add('data/menu/dialog/2d_dialog_1.gim', [op([50, 1, 32, 18], 'Yes', 'dialog'), op([93, 1, 33, 18], 'Back', 'dialog'),
    op([50, 20, 48, 18], 'No', 'dialog')], '\u306f\u3044/\u623b\u308b/\u3044\u3044\u3048; OK and the small YES/NO/OK/RETURN labels were already English')
add('data/ark/custom_pilot/cham_menu_moji.gim', [op([0, 14 * i, 56, 14], t, 'ink', align='right') for i, t in
    enumerate(['Name', 'Gender', 'Looks', 'Voice', 'Origin', 'Aptitude'])],
    '\u540d\u524d/\u6027\u5225/\u5bb9\u59ff/\u58f0/\u51fa\u8eab\u5730/\u9069\u6027\u691c\u67fb; TXOS widths -> 56, LAYO nodes widened (right-aligned at x=87 like the JP labels)')
add('data/ark/custom_pilot/cham_para_1.gim', [op([26 * c, 14 * r, 26, 14], STATS[c * 5 + r], 'ink') for c in range(2) for r in range(5)],
    '\u4f53\u529b \u5c04\u6483 \u683c\u95d8 \u547d\u4e2d \u9632\u5fa1 / \u53cd\u5fdc \u654f\u6377 \u6280\u91cf \u611f\u77e5 SP')
add('data/ark/custom_pilot/cham_parts_5.gim', [op([1, 1, 39, 14], 'Name', 'ink', size=13), op([1, 16, 39, 14], 'Gender', 'ink', size=13),
    op([1, 31, 39, 14], 'Origin', 'ink', size=13)], '\u540d\u524d/\u6027\u5225/\u51fa\u8eab\u5730; TXOS widths -> 39')
cps = [(0, 32), (32, 33), (65, 33), (98, 33), (131, 33), (164, 32), (196, 33), (229, 33), (262, 33), (295, 33)]
add('data/ark/custom_pilot/cp_sel_1.gim', [op([u + 2, 1, w - 4, 15], STATS[i], 'inkc', clear='sample:%d,1' % (u + 2)) for i, (u, w) in enumerate(cps)],
    'stat column headers')
# ---------------- P1
r5 = [([0, 0, 79, 13], 'CLEAR BONUS'), ([80, 0, 79, 13], 'MS RANK ADJ.'), ([0, 13, 79, 14], 'TIME BONUS'), ([80, 14, 73, 13], 'MS BONUS'),
      ([0, 27, 70, 13], 'HP BONUS'), ([70, 27, 93, 13], 'ASSIST BONUS'), ([0, 41, 97, 13], 'QUICK KILL BONUS'), ([0, 56, 25, 14], 'SUM'),
      ([27, 56, 105, 12], 'SPECIAL BONUS'), ([0, 70, 67, 13], 'TUNE ADJ.'), ([67, 69, 27, 14], ''), ([72, 83, 48, 14], 'SCORE'), ([1, 83, 70, 14], 'FUNDS EARNED')]
ops5 = [op(r, t, 'ink', size=11) for r, t in r5]
ops5 += [op([u, 98 + 13 * row, w, 13], STATS[row * 5 + i], 'white_o', size=10) for row in range(2)
         for i, (u, w) in enumerate([(0, 26), (26, 24), (50, 24), (74, 24), (98, 24)])]
add('data/ark/mission_result/2d_rslt_005.gim', ops5, 'result bonus list + stat names; \u5c0f\u8a08 -> SUM (25px slot); v0.4: \u5408\u8a08 -> SCORE (sprite 40 moved to the free 72,83 strip, unused "pt P" pixels cleared), \u30c8\u30fc\u30bf\u30ebG (node kakutokukin = \u7372\u5f97\u91d1) -> FUNDS EARNED, so the rows no longer read TOTAL / [TOTAL art] / TOTAL G')
add('data/ark/mission_result/2d_rslt_007.gim', [
    op([10, 0, 143, 9], '', 'bar', clear='rowmode'), op([10, 0, 40, 9], 'KILLS', 'bar', clear='none'),
    op([50, 0, 48, 9], 'DOWNED', 'bar', clear='none'), op([98, 0, 55, 9], 'POINTS', 'bar', clear='none'),
    op([10, 12, 143, 9], '', 'bar', clear='rowmode'), op([10, 12, 40, 9], 'CARGO', 'bar', clear='none'),
    op([50, 12, 48, 9], 'KILLS', 'bar', clear='none'), op([98, 12, 55, 9], 'POINTS', 'bar', clear='none'),
    op([92, 25, 33, 13], '1st', 'box', clear='colcopy:91'), op([139, 25, 32, 13], '2nd', 'box', clear='colcopy:138'),
    op([96, 44, 31, 13], '3rd', 'box', clear='colcopy:95'), op([140, 44, 31, 13], '4th', 'box', clear='colcopy:139')],
    '\u6483\u589c\u6570/\u88ab\u6483\u589c\u6570/\u7372\u5f97\u30dd\u30a4\u30f3\u30c8, \u30b3\u30f3\u30c6\u30ca(=CARGO), \u512a\u52dd/2\u4f4d/3\u4f4d/4\u4f4d')
add('data/ark/mission_result/2d_rslt_003.gim', [op([112, 188, 62, 14], 'TOTAL G', 'ink', size=12)], '\u30c8\u30fc\u30bf\u30ebG')
add('data/menu/mission/operator/opesel_moji.gim', [op([1, 15, 43, 11], 'SORTIES', 'white', size=11)], '\u51fa\u6483\u56de\u6570')
add('data/menu/main_menu/2d_myroom_04.gim', [op([3, 3, 230, 17], 'SELECT  VS BATTLE', 'menu'), op([3, 27, 230, 17], 'SELECT  SITUATION', 'menu')],
    'VS BATTLE/SITUATION <JP>; frame kept')
for n, h in (('26', 74), ('27', 50), ('28', 32)):
    add('data/ark/vsbattle_set/2d_setng_%s.gim' % n, [op([0, 0, 114, h], 'AUTO SELECT', 'auto', clear='inpaint')], '\u81ea\u52d5\u9078\u629e (JP removed by inpainting)')
add('data/menu/mission/platoon/taisen_07.gim', [op([0, 0, 102, 26], 'READY!', 'ready')], '\u6e96\u5099\u5b8c\u4e86')
# v0.6: GM\u5c02\u7528 = Gundam MEISTER only (GM = <JP>, not the GM suit); \u5f37\u5316 = Cyber-Newtype; CD/BM as defined on the
# 107/110 drop ' ONLY' (24 chars only fit at ~6 px; 'NO NT/CYBER-NT' is the negative tag)
# HOW TO 'About Auto Skills' page - same wording as the EBOOT tags (eb:3968b0..396938) and HOW TO pilot-restriction page
REST = {'000': 'NEWTYPE', '001': 'CYBER-NEWTYPE', '002': 'COORDINATOR', '003': 'BOOSTED MAN', '004': 'GUNDAM MEISTER', '005': 'ALL UNITS OK',
        '100': 'SPACE ONLY', '101': 'UNDERWATER ONLY', '102': 'GROUND ONLY', '103': 'NT/CYBER-NT ONLY', '104': 'NO NT/CYBER-NT', '105': 'CD/BM ONLY',
        '106': 'MEISTER ONLY', '107': 'SPACE, NT/CYBER-NT', '108': 'SPACE, CD/BM ONLY', '109': 'SPACE, MEISTER ONLY', '110': 'GROUND, NT/CYBER-NT',
        '111': 'GROUND, CD/BM ONLY', '112': 'GROUND, MEISTER ONLY', '113': 'GROUND ONLY\nNO NT/CYBER-NT', '114': 'AMPHIBIOUS', '115': 'GROUND, DESERT',
        '116': 'GROUND, DESERT\nCD/BM ONLY', '117': 'GROUND, ARCTIC', '118': 'GROUND, NO WATER'}
for k, t in REST.items():
    if '\n' in t:
        a, b = t.split('\n'); add('data/menu/face/rest/rest_%s.gim' % k, [op([0, 0, 96, 12], a, 'rest'), op([0, 12, 96, 12], b, 'rest')], 'restriction tag')
    else:
        add('data/menu/face/rest/rest_%s.gim' % k, [op([0, 0, 96, 12], t, 'rest')], 'restriction tag')
for k, t in {'200': "CAN'T SORTIE", '201': "CAN'T BOARD", '202': 'DUPLICATE', '203': 'FACTION LOCK', '204': 'RANK LOCK'}.items():
    add('data/menu/face/rest/rest_%s.gim' % k, [op([0, 0, 98, 24], t, 'stamp')], 'status stamp')
TITLES = {'mm_0600': 'Setsuna', 'mm_0605': 'Setsuna_EX', 'mm_0620': 'Endless Poem', 'mm_0625': 'Endless Poem_EX', 'mm_0630': 'Two Hearts',
          'mm_0635': 'Two Hearts_EX', 'mu_0540': 'I Want to Hold You, Gundam', 'mu_0545': 'I Want to Hold You, Gundam_EX',
          'mw_0450': 'Operation Gundam Capture', 'mw_0455': 'Operation Gundam Capture_EX'}
# title-card English now comes from work/img/title_cards.tsv (gen_title_cards.py, current glossary); the dict above is
# the round-2 wording, kept only as a fallback when the TSV has no entry.
for c, jp, en, src in spec_r3.cards():
    if c in TITLES: TITLES[c] = en
for k, t in TITLES.items():
    add('data/script/fesark/intro_%s.gim' % k, [op([0, 0, 384, 48], t, 'title')], 'mission title card in the v1.1 card style')
# ---------------- P2
FUDE = {'saku': 'MISSION', 'sen': '', 'kai': 'START', 'si': '', 'sei': 'SUCCESS', 'kou': '', 'situ': 'FAILED', 'pai': '', 'kan': 'COMPLETE',
        'ryou': '', 'kei': 'NEXT', 'zoku': 'PHASE', 'tai': 'BATTLE', 'shuu': 'END'}
for k, t in FUDE.items():
    add('data/script/fesark/2d_fude_%s.gim' % k, [op([0, 0, 64, 64], t, 'fude')], 'brush banner tile; 2nd kanji of shared pairs blank')
DEMO = {'bouei': 'DEFENSE', 'butai': 'SQUAD', 'butusi': 'SUPPLY', 'hakai': 'DESTROYED', 'hokyu': 'SUPPLY', 'kaisyu': 'PICKUP',
        'kakunin': 'SIGHTED', 'kanryou': 'COMPLETE', 'kougeki': 'ATTACK', 'mokuhyou': 'TARGET', 'seikou': 'SUCCESS', 'situpai': 'FAILED',
        'tetutai': 'RETREATED', 'titen': 'POINT', 'yugun': 'ALLIED', 'jikantyou': 'TIME UP', 'ninmuta': 'MISSION COMPLETE',
        'syourij': 'VICTORY TERMS CHANGED', 'datu': 'ESCAPED', 'gen': 'APPEARED', 'iki': 'AREA', 'ikusa': 'MISSION', 'ki': 'UNIT',
        'metu': 'OUT', 'ri': '', 'saku': '', 'sen': 'WIPED', 'syutu': '', 'tatu': 'REACHED', 'teki': 'ENEMY', 'tou': '', 'tyaku': 'ARRIVED',
        'zen': 'WIPED'}
TW = {'jikantyou': 192, 'ninmuta': 192, 'syourij': 288}
TWO = ('bouei', 'butai', 'butusi', 'hakai', 'hokyu', 'kaisyu', 'kakunin', 'kanryou', 'kougeki', 'mokuhyou', 'seikou', 'situpai', 'tetutai', 'titen', 'yugun')
# v0.6.4: the game draws these tiles as 48 px sprites at ~0.8 scale; a letter across a sprite boundary showed a seam
# line (v0.6.3 'RETRE|ATED', 'SUP|PLY'). 'seams' lays the word out so the white fill avoids those columns.
# ninmuta / syourij (3 and 5 seams) are left as before: avoiding every seam split the words too much.
SEAMED = TWO + ('jikantyou',)
for k, t in DEMO.items():
    w = TW.get(k, 96 if k in TWO else 48)
    kw = {'seams': list(range(48, w, 48))} if k in SEAMED else {}
    add('data/script/fesark/demo_%s.gim' % k, [op([0, 0, w, 48], t, 'demo', **kw)], 'objective banner tile')
KANA = [((36, 0), 'I'), ((108, 0), 'A'), ((72, 72), 'E'), ((144, 108), 'E'), ((144, 180), 'S'), ((72, 324), 'T'), ((108, 324), 'C')]
add('data/script/fesark/demo_kana.gim', [op([x, y, 36, 36], t, 'demo', size=30) for (x, y), t in KANA] + [op([145, 324, 12, 12], '', 'demo')],
    'only the kana used by banners: \u30a8\u30fc\u30b9 -> ACE, \u30db\u309c\u30a4\u30f3\u30c8 -> SITE (\u88dc\u7d66\u30dd\u30a4\u30f3\u30c8 = SUPPLY SITE); handakuten overlay blanked')
OPE = {'i300': 'DEFENSE TARGET SIGHTED', 'i301': 'DEFENSE TARGET LEAVING', 'i302': 'DEFENSE TARGET ESCAPED', 'i303': 'DEFENSE TARGET CRITICAL',
       'i304': 'DEFENSE TARGET DESTROYED', 'i305': 'ALLIES SIGHTED', 'i306': 'ALLIES MOVING', 'i307': 'ALLIES CRITICAL', 'i308': 'ALLIES DESTROYED',
       'i309': 'ALLIES WITHDREW', 'i310': 'ROUTE SECURED', 'i314': 'TARGET POINT SIGHTED',
       'w200': 'ENEMY MOVING', 'w201': 'ENEMY LOST', 'w202': 'ENEMY SHIP SIGHTED', 'w203': 'ENEMY SHIP MOVING', 'w204': 'ENEMY SHIP LOST',
       'w205': 'ENEMY ACE SIGHTED', 'w206': 'ENEMY ACE DOWNED', 'w207': 'ATTACK TARGET SIGHTED', 'w208': 'TARGET ESCAPING',
       'w209': 'TARGET ESCAPED', 'w210': 'TARGET CRITICAL', 'w211': 'TARGET DESTROYED', 'w212': 'ROUTE CUT OFF'}
for k, t in OPE.items():
    add('data/script/fesark/ope_%s.gim' % k, [op([0, 0, 168, 24], t, 'ope')], 'operator banner top line; English subtitle kept')
for k, t in {'i311': 'MIN', 'i312': 'SEC', 'i313': 'TARGETS'}.items():
    add('data/script/fesark/ope_%s.gim' % k, [op([0, 0, 168, 24], '', 'ope'), op([30, 0, 46, 24], 'LEFT', 'ope', align='right'),
        op([105, 0, 60, 24], t, 'ope', align='left')], '\u6b8b\u308a [n] \u5206/\u79d2/\u500b; the number is drawn by the game in the gap')
add('data/script/fesark/2d_ope151_0.gim', [op([1, 1, 35, 83], 'L\nI', 'cut'), op([37, 1, 35, 75], 'M\nI', 'cut'),
    op([73, 1, 40, 59], 'T', 'cut'), op([73, 61, 54, 19], '', 'cut'), op([1, 85, 49, 83], 'E\nR', 'cut'),
    op([1, 169, 58, 85], 'OFF', 'cut'), op([60, 169, 56, 85], '', 'cut')],
    '\u30ea \u30df \u30c3 \u30fc \u30bf \u89e3 \u9664 glyph sprites -> LI MI T _ ER / OFF _  = LIMITER OFF')
add('data/script/fesark/2d_ope_028.gim', [op([1, 75, 70, 84], 'ACT', 'cut', font='serif'), op([72, 76, 72, 83], 'IVE', 'cut', font='serif')],
    '\u767a\u52d5 -> ACT|IVE (EXAM ACTIVE), serif to match EXAM')
add('data/script/fesark/2d_ope200_0.gim', [op([0, 16, 144, 38], 'ENEMY AWAKENED', 'cut', size=36),
    op([0, 80, 152, 46], 'ENEMY AWAKENED', 'cutglow')], '\u6575\u6a5f\u899a\u9192 (sharp + glow layer)')
for im in IM: im.setdefault('round', 2)
ARKS = [{'path': 'data/ark/custom_pilot/charamake.ark', 'tex': 'data/ark/custom_pilot', 'round': 2,
         'txos': [[i, {'w': 56}] for i in (8, 9, 10, 11, 12)] + [[i, {'w': 39}] for i in (39, 40)],
         # round 3 fix: on-screen size comes from the LAYO node (sprite is scaled to node w/h), so widen the nodes too.
         # JP labels were right-aligned at x=87 inside the 93px buttons (moji_5 overhung to 93); English is right-aligned
         # in 56px sprites placed at x=31 (all six end at 87). cham_parts_5 labels are left-aligned: only w/pivot change.
         # v0.3 fix (playtest v0.2 issue 1 'GendeM'): the gender value is drawn by code at a fixed x right after the label
         # (JP \u6027\u5225 ink ended at x=220). English 'Gender' ink is 37 px, so p01 moves 197 -> 184 to end at 220 again.
         'layo': [['cam_menu_moji_%d' % i, {'w': 56, 'ax': 28, 'x': 31}] for i in range(5)] + [['cam_menu_moji_5', {'x': 31}],
                  ['cam_back_panel_p00', {'w': 39, 'ax': 19}], ['cam_back_panel_p01', {'w': 39, 'ax': 19, 'x': 184}]],
         'notes': 'Pilot Edit labels: TXOS + LAYO widths'}]
ST.update(spec_r3.STYLES)
IM += spec_r3.images()
ARKS += [dict(a, round=3) for a in spec_r3.ARKS]
ARKS += [{'path': 'data/ark/mission_result/result_0.ark', 'tex': 'data/ark/mission_result', 'round': 4,
          'txos': [[40, {'u': 72, 'v': 83, 'w': 48}]], 'layo': [['housyu_moji13', {'w': 48, 'ax': 24}], ['kakutokukin', {'x': 275}]],
          'notes': 'v0.4 low #7/#16: \u5408\u8a08 label sprite 40 moved to the free 72,83 strip (48 px, up to the G sprite at x=120; FINAL SCORE only fit at a smaller size, so SCORE), node widened 1:1; v0.6 (issues_v0.5.1 #1): kakutokukin x 269 -> 275 so FUNDS EARNED ink starts at the row-label column (JP \u30c8\u30fc\u30bf\u30ebG ink also starts at 275; label ends 345 < digits at 361)'}]
json.dump({'fonts': F, 'styles': ST, 'images': IM, 'arks': ARKS}, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
print(len(IM), 'images,', len(ARKS), 'arks')
