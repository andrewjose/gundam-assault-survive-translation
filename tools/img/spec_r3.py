#!/usr/bin/env python3
"""Round 3 of the GAS English image pass (imported by gen_spec.py): our own English for every GIM that the
third-party v1.1 patch translated (except the HOW TO pages data/ark/option/tips_gim/*, done by another pass).
Title-card wording comes from work/img/title_cards.tsv (regenerate with gen_title_cards.py from the glossary).
Card JP text was read off each original card (often NOT the menu name of that mission).
ARK edits (TXOS rects + LAYO node size/position) are in ARKS; build_out.py applies them."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS_TSV = os.path.join(HERE, '../../work/img/title_cards.tsv')

STYLES = {
 'w':    {'font': 'cond', 'fill': [255, 255, 255], 'align': 'left', 'size': 13, 'min': 7},
 'wc':   {'font': 'cond', 'fill': [255, 255, 255], 'align': 'center', 'size': 13, 'min': 7},
 'wh':   {'font': 'cond', 'fill': [255, 255, 255], 'outline': [64, 64, 64], 'ow': 1, 'oa': 0.14, 'align': 'left', 'size': 13, 'min': 7},
 'wsh':  {'font': 'cond', 'fill': [255, 255, 255], 'outline': [0, 0, 0], 'ow': 1, 'oa': 0.5, 'align': 'center', 'size': 20, 'min': 9},
 'g64':  {'font': 'cond', 'fill': [64, 64, 64], 'align': 'left', 'size': 13, 'min': 7},
 'g70':  {'font': 'cond', 'fill': [70, 70, 70], 'align': 'left', 'size': 12, 'min': 7},
 'emb':  {'font': 'cond', 'fill': [86, 86, 86], 'align': 'center', 'size': 11, 'min': 6, 'lines': 2, 'lh': 0.85},
 'fuka': {'font': 'cond', 'fill': [225, 255, 222], 'outline': [2, 253, 1], 'ow': 1, 'oa': 0.35, 'align': 'center', 'size': 14, 'min': 8},
}

R2_CARDS = {'mm_0600', 'mm_0605', 'mm_0620', 'mm_0625', 'mm_0630', 'mm_0635', 'mu_0540', 'mu_0545', 'mw_0450', 'mw_0455'}

STATS = ['STA', 'SHT', 'MEL', 'ACC', 'DEF', 'REA', 'AGI', 'SKL', 'SEN', 'SP']   # \u4f53\u529b \u5c04\u6483 \u683c\u95d8 \u547d\u4e2d \u9632\u5fa1 / \u53cd\u5fdc \u654f\u6377 \u6280\u91cf \u611f\u77e5 SP


def cards():
    out = []
    for l in open(CARDS_TSV, encoding='utf-8').read().splitlines():
        if l and not l.startswith('#'):
            c, jp, en, src = l.split('\t'); out.append((c, jp, en, src))
    return out


def T(rect, text, style, clear='transparent', **kw):
    d = {'rect': rect, 'text': text, 'style': style, 'clear': clear}; d.update(kw); return d


def TT(rect, text, group='reg', style='wh'):
    return T(rect, text, style, valign='top', dy=1, **({'group': group} if group else {}))


def images():
    IM = []
    def add(src, ops, notes=''): IM.append({'src': src, 'ops': ops, 'notes': notes, 'round': 3})
    # ---------------- pause menu (p_menu.ark)
    add('data/ark/pause_menu/p_menu_iia1.gim', [
        # v0.4 low #4: one left-aligned sprite per header like the JP \u52dd\u5229\u6761\u4ef6/\u6557\u5317\u6761\u4ef6 (was Victory|Defeat right-aligned in 44 px +
        # a shared 26 px 'Terms' cell that forced a small size); the \u6761\u4ef6 sprite 38 now points at a transparent 4x4 cell.
        T([1, 2, 86, 14], '', 'w'), T([33, 97, 90, 14], '', 'w'), T([1, 112, 4, 4], '', 'w'),
        T([1, 2, 86, 14], 'Victory Terms', 'w', size=14, group='vt'), T([33, 97, 90, 14], 'Defeat Terms', 'w', size=14, group='vt'),
        T([1, 17, 65, 13], 'Resume Battle', 'w', group='m', valign='top', dy=1), T([1, 97, 30, 13], 'Battle', 'w', group='m', valign='top', dy=1),
        T([1, 31, 48, 13], 'Camera', 'w', group='m', valign='top', dy=1), T([76, 17, 50, 13], 'Cockpit', 'w', group='v', valign='top', dy=1),
        T([64, 31, 24, 13], 'Rear', 'w', group='v', valign='top', dy=1), T([93, 31, 24, 13], 'View', 'w', group='v', valign='top', dy=1),
        T([1, 45, 58, 13], 'Change BGM', 'w', group='m', valign='top', dy=1), T([73, 50, 54, 14], 'Battle Log', 'w', size=14, group='mr'),
        T([1, 59, 61, 13], 'Full Map /', 'w', group='m', valign='top', dy=1), T([81, 73, 45, 13], 'Log', 'w', group='m', valign='top', dy=1),
        T([1, 73, 75, 13], 'Abort Mission', 'w', group='m', valign='top', dy=1)],
        '\u52dd\u5229/\u6557\u5317 + \u6761\u4ef6, \u6226\u95d8\u306b\u623b\u308b, \u8996\u70b9\u5909\u66f4, [\u30b3\u30af\u30d4\u30c3\u30c8/\u5f8c\u65b9 + \u8996\u70b9], BGM\u5909\u66f4, \u6226\u95d8\u30ed\u30b0, \u5168\u4f53\u30de\u30c3\u30d7\u30fb + \u6226\u95d8 + \u30ed\u30b0\u78ba\u8a8d, \u4f5c\u6226\u4e2d\u65ad; '
        '\u52dd\u5229, \u6557\u5317 and the \u6226\u95d8 sub-sprite moved to the free rows 97-110 (TXOS + LAYO in p_menu.ark)')
    # ---------------- shop (shop.ark)
    # v0.3 playtest #26: shop side menu labels repacked (TXOS/LAYO in ARKS shop.ark): one size (group 'tab'), all right-aligned at
    # x=66 like the JP, MS/MA/SFS redrawn in the same font, \u958b\u767a\u8a08\u753b = one 'R&D Plans' sprite (the separate \u8a08\u753b piece is blanked).
    TB = lambda r, t: T(r, t, 'w', align='right', dx=-1, size=12, group='tab')
    add('data/ark/shop/shop_moji_0.gim', [T([1, 26, 62, 13], '', 'w')] + [T([1, y, 61, 13], '', 'w') for y in (40, 54, 68, 82)] + [
        T([1, 1, 33, 11], 'Funds', 'w'), T([55, 1, 20, 10], 'Notes', 'w', group='top'), T([77, 1, 25, 10], 'Limit', 'w', group='col'),
        T([64, 12, 26, 10], 'Size', 'w', group='col'), T([64, 23, 26, 10], 'Rank', 'w', group='col'), T([71, 34, 21, 10], 'Status', 'w'),
        TB([1, 26, 62, 13], 'MS/MA/SFS'), TB([1, 40, 30, 13], 'Pilots'), T([63, 45, 29, 10], 'Cost', 'w', group='col'), TB([31, 54, 31, 13], 'Titles'),
        TB([31, 40, 31, 13], 'Parts'), T([64, 56, 26, 10], 'Traits', 'w', group='col'), T([64, 67, 32, 10], 'Owned', 'w', group='col'),
        TB([1, 68, 61, 13], 'R&D Plans'), TB([1, 54, 30, 13], 'Skills'), T([64, 78, 22, 10], 'Type', 'w', group='col'),
        TB([1, 82, 61, 13], 'Secrets'), T([1, 96, 20, 10], 'Name', 'w', group='nt'), T([1, 107, 22, 10], 'Title', 'w'),   # v0.6.1 #9: own size (11 px = Cost); TXOS 107 + node plate_tit_3 w 22
        
        T([64, 100, 51, 10], 'Plan Name', 'w')],
        '\u6240\u6301\u91d1 \u5099\u8003 \u5236\u9650 \u30b5\u30a4\u30ba \u30e9\u30f3\u30af /\u72b6\u6cc1 \u30d1\u30a4\u30ed\u30c3\u30c8 \u5fc5\u8981G(=Cost) \u79f0\u53f7 \u30d1\u30fc\u30c4 \u7279\u6027 \u6240\u6301\u6570 \u958b\u767a(=R&D) \u30b9\u30ad\u30eb \u7a2e\u985e \u30b7\u30fc\u30af\u30ec\u30c3\u30c8 \u540d\u79f0 \u79f0\u53f7 \u958b\u767a\u8a08\u753b\u540d')
    TABDY = 1   # ('Other' uses TABDY-1: its 'h' ascender is 1 px taller than the caps -> same baseline) v0.6.1 #9: shop Titles tabs, same cap line (y = 1 + ow + TABDY = 2) for Group 1-3 / ABC / Other
    add('data/ark/shop/shop_moji_1.gim', [
        T([2, 1, 32, 12], '', 'wh'), T([1, 15, 35, 12], '', 'wh'), T([2, 29, 33, 12], '', 'wh'),
        # v0.4 #31 (decision: neutral labels, kana sort order + save indices unchanged): sprites 122-124 widened to 40 px
        # (TXOS/LAYO in ARKS shop.ark) so 'Group N' keeps the k-group size of ABC/Other; centred in the 66 px tabs
        T([2, 1, 40, 12], 'Group 1', 'wh', group='k', align='center', valign='top', dy=TABDY), T([1, 15, 40, 12], 'Group 2', 'wh', group='k', align='center', valign='top', dy=TABDY),
        T([2, 29, 40, 12], 'Group 3', 'wh', group='k', align='center', valign='top', dy=TABDY),
        T([1, 43, 25, 12], 'ABC', 'wh', group='k', valign='top', dy=TABDY), T([29, 43, 25, 12], 'Other', 'wh', group='k', valign='top', dy=TABDY - 1), T([56, 50, 25, 13], '', 'wh'),
        # v0.6.1 #8: 'Skill Name' was 8 px with the 'wh' halo in a 38 px cell; now plain 'w' like Type/Limit/Cost (11 px) in
        # 47 px (x 81-127, TXOS 128 + node plate_skill_3 w 47)
        T([83, 50, 38, 10], '', 'w'), T([81, 50, 47, 10], 'Skill Name', 'w')],
        'kana sort tabs \u3042-\u3055/\u305f-\u306f/\u307e-\u308f -> Group 1/2/3 (v0.4 #31); \u82f1\u8a9e ABC, \u8a18\u53f7 Other, \u8a08\u753b blank (v0.3 #26: R&D Plans is one sprite in shop_moji_0), \u30b9\u30ad\u30eb\u540d')
    add('data/ark/shop/shop_moji_2.gim', [T([0, 0, 47, 13], 'Base MS', 'w'), T([49, 0, 76, 13], 'Custom Parts', 'w'),
        T([0, 14, 106, 13], 'Tune Points Needed', 'w')], '\u57fa\u790eMS, \u30ab\u30b9\u30bf\u30e0\u30d1\u30fc\u30c4, <JP>')
    add('data/ark/shop/shop_moji_3.gim', [T([1, 1, 86, 10], 'MS/MA/SFS Name', 'w'), T([89, 1, 38, 10], 'Part Name', 'w'),
        T([1, 13, 53, 10], 'Name', 'w'), T([56, 13, 52, 10], 'Secrets', 'w')], 'MS/MA/SFS\u540d, \u30d1\u30fc\u30c4\u540d, \u540d\u524d, \u30b7\u30fc\u30af\u30ec\u30c3\u30c8')
    sp = [([0, 0, 72, 12], 'Points Left'), ([108, 0, 28, 12], 'Power'), ([0, 12, 72, 12], 'Physical Defense'), ([80, 12, 28, 12], 'Velocity'),
          ([108, 12, 28, 12], 'Ammo'), ([0, 24, 72, 12], 'Beam Defense'), ([80, 24, 56, 12], 'Accuracy'), ([0, 36, 38, 12], 'Mobility'),
          ([44, 36, 14, 12], 'Ti'), ([58, 36, 14, 12], 'tle'), ([80, 36, 56, 12], 'Rapid Fire'), ([0, 48, 76, 12], 'Thruster Output'),
          ([80, 48, 60, 12], 'Charge Power'), ([0, 60, 76, 12], 'Thruster Speed'), ([0, 72, 72, 12], 'Radar'), ([0, 84, 72, 12], 'Balancer'),
          ([0, 96, 72, 12], 'Turn Speed'), ([0, 108, 72, 12], 'Reload')]
    grp = lambda r, t: {'Ti': 'l', 'tle': 'l', 'Velocity': None}.get(t, 'l' if r[0] == 0 else 'r')
    ops = [T(r, t, 'w', **dict({'align': 'right'} if t == 'Ti' else {}, **({'group': grp(r, t)} if grp(r, t) else {}))) for r, t in sp]
    cells = [(80, 60), (108, 60), (80, 72), (108, 72), (80, 84), (108, 84), (80, 96), (108, 96), (80, 108), (108, 108)]
    ops += [T([u, v, 28, 12], STATS[i], 'w', group='stat') for i, (u, v) in enumerate(cells)]
    add('data/ark/shop/shop_paramoji.gim', ops, '\u6b8b\u30dd\u30a4\u30f3\u30c8 \u5a01\u529b \u5b9f\u5f3e\u9632\u5fa1 \u5f3e\u901f \u5f3e\u6570 \u30d3\u30fc\u30e0\u9632\u5fa1 \u547d\u4e2d\u7387 \u6a5f\u52d5\u6027 \u79f0\u53f7 \u9023\u5c04\u56de\u6570 \u30b9\u30e9\u30b9\u30bf\u30fc\u51fa\u529b \u7a81\u9032\u653b\u6483\u529b '
        '\u30b9\u30e9\u30b9\u30bf\u30fc\u901f\u5ea6 \u30ec\u30fc\u30c0\u30fc\u6027\u80fd \u30d0\u30e9\u30f3\u30b5\u30fc \u65cb\u56de\u901f\u5ea6 \u30ea\u30ed\u30fc\u30c9\u6027\u80fd; pilot stat = two 14px kanji tiles drawn as one word '
        '(2nd-tile LAYO nodes moved 3px left in shop.ark so the tiles touch)')
    # ---------------- option (option.ark)
    # v0.3 playtest #13: one size for the plain labels = the original English BGM / HOW TO art (cap height 11 px, ink ends x=77);
    # the two labels followed by the (on)/(off) sprite only show sprite x 20-77 (the bracket sprite covers the rest, as in JP),
    # so they share their own (largest fitting) size.
    add('data/ark/option/opt_02.gim', [T([0, 16 * i, 80, 16], t, 'w', align='right', dx=-2, size=16, group='o1') for i, t in
        enumerate(['Controls', 'Save/Load', 'Volume', 'Secrets'])] + [T([20, 64, 60, 16], 'Custom Sound', 'w', align='right', dx=-2, size=16, group='o2'),
        T([0, 80, 80, 16], '', 'w'), T([20, 80, 60, 16], 'Data Install', 'w', align='right', dx=-2, size=16, group='o2'),
        T([28, 96, 52, 16], 'BGM', 'w', align='right', dx=-2, size=16, group='o1'), T([28, 112, 52, 16], 'HOW TO', 'w', align='right', dx=-2, size=16, group='o1')],
        '\u30b3\u30f3\u30c8\u30ed\u30fc\u30eb \u30bb\u30fc\u30d6/\u30ed\u30fc\u30c9 \u30dc\u30ea\u30e5\u30fc\u30e0 \u30b7\u30fc\u30af\u30ec\u30c3\u30c8 \u30ab\u30b9\u30bf\u30e0\u30b5\u30a6\u30f3\u30c9 <JP>; BGM / HOW TO (original thin Latin art) redrawn in the same font')
    # v0.3 playtest #14: HOW TO category side menu (tips.ark tips_menu/menu_moji_0-7, atlas tip_00.gim 174x37).
    # The JP katakana cells are too narrow for English, so the label sprites are repacked (TXOS in ARKS) into the
    # free strips of the atlas; MS/MA/SFS (original Latin art, sprite 49) and sprites 56/58 stay. One size for all.
    add('data/ark/option/tip_00.gim', [T(r, t, 'w', align='right', dx=-1, size=13, group='tm') for r, t in [
        ([0, 0, 48, 12], 'Pilots'), ([49, 0, 77, 12], 'MS/MA/SFS'), ([127, 0, 47, 12], 'Tactics'), ([0, 12, 57, 12], 'Sortie Prep'),
        ([58, 12, 55, 12], 'Situations'), ([114, 12, 40, 12], 'Shop'), ([0, 25, 46, 12], 'Network'), ([47, 25, 44, 12], 'Options')]],
        '\u30d1\u30a4\u30ed\u30c3\u30c8 \u6226\u8853\u6307\u5357 \u51fa\u6483\u6e96\u5099 \u30b7\u30c1\u30e5\u30a8\u30fc\u30b7\u30e7\u30f3 \u30b7\u30e7\u30c3\u30d7 \u901a\u4fe1 \u30aa\u30d7\u30b7\u30e7\u30f3; MS/MA/SFS (thin original art) redrawn in the same font; sprites repacked in tips.ark')
    # ---------------- VS battle setup (taisen_0/1/2.ark)
    # v0.3 playtest #29: VS mode menu (rule_panel) = Battle / Score Battle / Container Battle / Kill Count Battle / Squad Battle,
    # all in group 'rm' (11 px, right-aligned). \u5bfe\u6226 sprite 21 widened into the free columns 61-75, \u5f97\u70b9 sprite 22 now only for
    # the menu (regulation \u5f97\u70b9 node points at the other \u5f97\u70b9 sprite 29), \u6483\u589c\u6570 (24) and \u5c0f\u968a\u6226 (26) moved to free rows 48-63 of
    # taisen_02.gim (TXOS tex change). See ARKS taisen_0.ark.
    RM = lambda r, t: T(r, t, 'wh', align='right', dx=-1, valign='top', dy=1, size=11, group='rm')
    add('data/ark/vsbattle_set/taisen_01.gim', [T([61, 1, 67, 14], '', 'w'), T([83, 16, 37, 13], '', 'w'), T([1, 30, 37, 13], '', 'w'),
        T([116, 30, 12, 13], '', 'w'), T([27, 44, 12, 13], '', 'w'), T([78, 44, 24, 13], '', 'w'), T([27, 58, 28, 13], '', 'w'), T([82, 16, 40, 13], '', 'w'), T([1, 30, 38, 13], '', 'w'), T([32, 86, 1, 13], '', 'w'),
        RM([62, 1, 30, 13], 'Battle'), RM([93, 1, 35, 14], 'Score'), RM([1, 16, 80, 13], 'Container Battle')] + [TT(*x) for x in [
        ([40, 30, 24, 13], 'Limit'),
        ([66, 30, 23, 13], 'Time'), ([91, 30, 24, 13], 'Score'),
        ([1, 44, 24, 13], 'Max'), ([41, 44, 35, 13], 'Map'),
        ([104, 44, 24, 13], 'Hour'), ([1, 58, 24, 13], 'Sortie'),
        ([57, 58, 64, 13], 'Pilot]'), ([1, 72, 62, 13], 'Operator'),
        # v0.4 low #12: Re-/Val/Weather/Terrain] were outside group 'reg' (cells too small -> each shrank on its own);
        # sprites repacked into wider cells (TXOS 34, 37, 30, 32 in taisen_0.ark), all in group 'reg' now
        ([1, 30, 38, 13], 'Weather'), ([82, 16, 39, 13], 'Terrain]'), ([78, 44, 24, 13], 'Re-'), ([27, 58, 28, 13], 'Val'),
        ([71, 72, 47, 13], 'Same Team'), ([33, 86, 45, 13], 'MS Rank'), ([80, 86, 47, 13], 'Tuning'),
        ([1, 100, 58, 13], 'SP Gauge'), ([61, 100, 66, 13], 'I-Field'), ([1, 114, 82, 13], 'Custom Parts'),
        ([85, 114, 33, 13], 'Auto')]],
        '\u5bfe\u6226 \u5f97\u70b9 \u30b3\u30f3\u30c6\u30ca\u4e89\u596a\u6226 \u6483\u589c\u6570 \u5c0f\u968a\u6226 \u5236\u9650 \u6642\u9593 \u5f97\u70b9 \u518d \u4e0a\u9650 \u5024 \u30de\u30c3\u30d7 \u5929\u5019 \u6642\u523b(=Hour) \u51fa\u6483 \u5730\u5f62] \u30d1\u30a4\u30ed\u30c3\u30c8] \u30aa\u30da\u30ec\u30fc\u30bf\u30fc '
        '\u30c1\u30fc\u30e0\u5185 MS\u30e9\u30f3\u30af \u30c1\u30e5\u30fc\u30f3 SP\u30b2\u30fc\u30b8 I\u30d5\u30a3\u30fc\u30eb\u30c9 \u30ab\u30b9\u30bf\u30e0\u30d1\u30fc\u30c4 \u30aa\u30fc\u30c8; brackets kept; \u5236\u9650\u6642\u9593 row reordered in taisen_0.ark LAYO')
    add('data/ark/vsbattle_set/taisen_02.gim', [T(r, t, 'wh' if t in ('Skills', 'Special', 'Phase Shift') else 'w', size=9, valign='top', dy=1) for r, t in [([1, 1, 36, 13], 'Skills'), ([39, 1, 60, 13], 'Special'),
        ([101, 1, 24, 13], 'OK'), ([1, 15, 81, 13], 'Phase Shift'), ([1, 29, 84, 13], 'Restore Defaults')]] +   # v0.6.1 #11: labels 'wh' like taisen_01
        [RM([1, 49, 47, 13], 'Kill Count'), RM([49, 49, 60, 13], 'Squad Battle')],
        '\u30b9\u30ad\u30eb \u30b9\u30da\u30b7\u30e3\u30eb \u6c7a\u5b9a \u30d5\u30a7\u30a4\u30ba\u30b7\u30d5\u30c8 \u521d\u671f\u8a2d\u5b9a\u306b\u623b\u3059')
    add('data/ark/vsbattle_set/taisen_03.gim', [T([26, 83, 13, 14], '»', 'wc'), T([42, 83, 58, 14], 'Pilot', 'w', group='t3', valign='top', dy=1),
        T([116, 93, 11, 11], 'GO', 'wc'), T([116, 106, 11, 11], '', 'wc'), T([3, 98, 24, 14], 'Auto', 'w', group='t3', valign='top', dy=1),
        T([31, 98, 26, 14], 'Select', 'w', group='t3', valign='top', dy=1), T([1, 113, 67, 14], "Don't Use", 'w', group='t3', valign='top', dy=1)],
        '\u3078 -> », \u30d1\u30a4\u30ed\u30c3\u30c8, \u51fa/\u6483 (vertical tiles) -> GO/blank, \u81ea\u52d5 \u9078\u629e, \u4f7f\u7528\u3057\u306a\u3044')
    add('data/ark/vsbattle_set/taisen_04.gim', [T([0, 0, 57, 26], 'WAITING', 'w', align='center', size=22)], '\u5f85\u6a5f (STANDBY subtitle kept)')
    add('data/ark/vsbattle_set/taisen_fuka1.gim', [T([0, 0, 56, 16], "CAN'T SORTIE", 'fuka')], '\u51fa\u6483\u4e0d\u53ef')
    # ---------------- my room / main menu
    OPS = ['Noel Anderson', 'Hoa Blanchette', 'Yuki Nakasato', 'Ann Freeberg', 'Ellen Rochefil', 'Miyu Takizawa', 'Female Soldier',
           'Maureen Kitamura', 'Charlotte Hebner']
    add('data/menu/main_menu/2d_myroom_00.gim', [T([0, 10 * i, 64, 9], n, 'wc', size=10, min=6, group='n') for i, n in enumerate(OPS)],
        'operator names (glossary operator entries)')
    add('data/menu/main_menu/2d_myroom_01.gim', [
        T([237, 2, 13, 13], '', 'w'), T([237, 16, 13, 13], '', 'w'), T([1, 46, 49, 14], 'Sorties', 'w', size=14, group='mr'),
        T([1, 61, 37, 14], 'Kills', 'w', size=14, group='mr'), T([41, 61, 36, 14], 'Parts', 'w', size=14, group='mr'), T([1, 76, 49, 14], 'Downed', 'w', size=14, group='mr'),
        T([193, 87, 37, 14], 'Funds', 'w', size=14, group='mr'), T([1, 91, 60, 14], 'Pilots', 'w', size=14, group='mr'),
        T([193, 102, 60, 14], 'Play Time', 'w', size=14, group='mr'), T([1, 106, 60, 14], 'Missions', 'w', size=14, group='mr')],
        '\u56de/\u6a5f counters blanked (they follow a number), \u51fa\u6483\u56de\u6570 \u6483\u589c\u6570 \u30d1\u30fc\u30c4 \u88ab\u6483\u589c\u6570 \u6240\u6301\u91d1 \u30d1\u30a4\u30ed\u30c3\u30c8 \u30d7\u30ec\u30a4\u6642\u9593 \u30df\u30c3\u30b7\u30e7\u30f3')
    # ---------------- squad formation (henesi.ark)
    add('data/menu/mission/platoon/2d_hensei_03.gim', [T([0, 0, 75, 22], 'SQUAD READY', 'wsh')], '\u7de8\u6210\u5b8c\u4e86 (big)')
    add('data/menu/mission/platoon/2d_hensei_name.gim', [
        T([1, 1, 28, 13], 'Sortie', 'w', group='b'), T([32, 1, 28, 13], 'Standby', 'w', group='b'), T([63, 1, 30, 13], 'Save', 'w', group='b'),
        T([1, 15, 53, 13], 'Load', 'w', group='c'), T([57, 15, 69, 13], "Don't Use", 'w', group='c'), T([1, 30, 69, 13], 'Choose SFS', 'w', group='c'),
        T([72, 30, 51, 13], 'Done', 'w', group='c'), T([1, 45, 47, 12], 'Sorties', 'w', group='d'), T([50, 45, 60, 12], 'Saved Squads', 'w', group='d'),
        T([1, 59, 28, 12], 'Sortie', 'w', group='b'), T([31, 59, 28, 12], 'Standby', 'w', group='b'),
        T([70, 82, 57, 26], 'WAITING', 'w', align='center', size=22)],
        '\u51fa\u6483 \u5f85\u6a5f \u4fdd\u5b58 \u547c\u3073\u51fa\u3057 \u4f7f\u7528\u3057\u306a\u3044 SFS\u9078\u629e\u3078 \u7de8\u6210\u5b8c\u4e86 \u51fa\u6483\u56de\u6570 \u5c0f\u968a\u30b9\u30c8\u30c3\u30af; big \u5f85\u6a5f -> WAITING (STANDBY kept)')
    # ---------------- tune / select (select.ark, tune.ark)
    MOVE = [(0, 'TRANS-\nFORM'), (24, 'TRACKS'), (48, 'HOVER'), (72, 'THRUST'), (96, 'FLIGHT'), (120, 'UNDER-\nWATER')]
    add('data/menu/mission/tune/sel_icon.gim', [T([42, v + 2, 36, 20], t, 'emb', clear='rgba:0,0,0,25') for v, t in MOVE],
        '\u5909\u5f62\u53ef\u80fd \u30ad\u30e3\u30bf\u30d4\u30e9\u79fb\u52d5 \u30db\u30d0\u30fc\u79fb\u52d5 \u30b9\u30e9\u30b9\u30bf\u30fc\u79fb\u52d5 \u98db\u884c\u79fb\u52d5 \u6c34\u4e2d\u79fb\u52d5 (movement-type icons)')
    ops = [T([0, 0, 57, 12], 'Points Left', 'g70', group='l'), T([60, 0, 64, 12], 'Charge Power', 'g70', group='r', pad=1),
           T([0, 12, 72, 12], 'Physical Defense', 'g70', group='l'), T([72, 12, 54, 12], '', 'g70'), T([85, 12, 41, 12], 'Accuracy', 'g70', group='r', clear='none'),
           T([0, 24, 72, 12], 'Beam Defense', 'g70', group='l'), T([72, 24, 54, 12], 'Rapid Fire', 'g70', group='r'), T([0, 36, 45, 12], 'Mobility', 'g70', group='l'),
           T([45, 36, 12, 12], 'Ti', 'g70', align='right', group='l'), T([58, 36, 12, 12], 'tle', 'g70', group='l'),
           T([99, 37, 27, 12], '', 'g70'), T([100, 37, 26, 12], 'Power', 'g70', group='r', clear='none'),
           T([0, 48, 72, 12], '', 'g70'), T([0, 48, 70, 12], 'Thruster Output', 'g70', group='l', clear='none'),
           T([71, 49, 29, 12], '', 'g70'), T([72, 49, 26, 12], 'Velocity', 'g70', clear='none'),
           T([99, 49, 27, 12], '', 'g70'), T([100, 49, 26, 12], 'Ammo', 'g70', group='r', clear='none'),
           T([0, 60, 72, 12], '', 'g70'), T([0, 60, 70, 12], 'Thruster Speed', 'g70', group='l', clear='none'),
           T([0, 72, 72, 12], 'Radar', 'g70', group='l'), T([0, 84, 72, 12], 'Balancer', 'g70', group='l'), T([0, 96, 72, 12], 'Turn Speed', 'g70', group='l'),
           T([0, 108, 72, 12], 'Reload', 'g70', group='l'), T([0, 120, 38, 12], 'Funds', 'g70'), T([38, 120, 36, 12], 'Durability', 'g70')]
    cells = [(72, 60), (100, 60), (72, 72), (100, 72), (72, 84), (100, 84), (72, 96), (100, 96), (72, 108), (100, 108)]
    ops += [T([u, v, 26, 12], STATS[i], 'g70', group='stat') for i, (u, v) in enumerate(cells)]
    add('data/menu/mission/tune/sel_paramoji.gim', ops, 'tune/select stat names (overlapping duplicate crops cleared together); '
        'pilot stats in the 26px label sprites; the 12-14px 2nd-kanji sub-sprites (plt_para_10-19) show part of the abbreviation')
    add('data/menu/mission/tune/tune_icon.gim', [T([0, 31, 32, 12], 'Funds', 'g64'), T([40, 31, 32, 12], 'Durability', 'g64')],
        '\u6240\u6301\u91d1, \u8010\u4e45\u529b')
    add('data/menu/mission/tune/tune_tuika.gim', [T([67, 24, 25, 13], 'ABC', 'g64', group='ta'), T([93, 24, 25, 13], 'Other', 'g64', group='ta'),
        T([0, 99, 35, 13], 'A-SA', 'g64', align='center', group='k'), T([35, 99, 35, 13], 'TA-HA', 'g64', align='center', group='k'),
        T([70, 99, 35, 13], 'MA-WA', 'g64', align='center', group='k')], '\u82f1\u8a9e \u8a18\u53f7, kana sort tabs \u3042\uff5e\u3055/\u305f\uff5e\u306f/\u307e\uff5e\u308f romanized')
    # ---------------- mission title cards (wording: title_cards.tsv)
    for c, jp, en, src in cards():
        if c in R2_CARDS: continue   # built by gen_spec.py (round-2 entries), same TSV wording
        add('data/script/fesark/intro_%s.gim' % c, [T([0, 0, 384, 48], en, 'title')], 'mission title card: %s (%s)' % (jp, src))
    return IM


# ARK edits. LAYO 'x' values given as strings are filled in by build_out.py from measured text widths (MEASURE).
ARKS = [
 {'path': 'data/ark/option/tips.ark', 'tex': 'data/ark/option', 'round': 4,
  # order matters: ark_patch refuses a rect that overlaps another sprite's CURRENT rect
  'txos': [[48, {'w': 48}], [54, {'u': 127, 'w': 47}], [50, {'u': 58, 'w': 55}], [55, {'u': 114, 'w': 40}],
           [51, {'w': 57}], [53, {'u': 47, 'w': 44}], [52, {'w': 46}]],
  # v0.6.2 (issues_v0.6.1 #15): JP row 4 = \u901a\u4fe1 (tips_data category 4), row 5 = \u30b7\u30e7\u30c3\u30d7; the repack had drawn 'Shop' into
  # sprite 55 (row 4) and 'Network' into sprite 52 (row 5) -> labels swapped. Nodes now point at the right sprites.
  'layo': [['menu_moji_%d' % i, dict({'w': w, 'ax': w // 2, 'x': 86 - w}, **({'spr': sp} if sp is not None else {}))]
           for i, w, sp in [(0, 48, None), (2, 57, None), (3, 55, None), (4, 46, 52), (5, 40, 55), (6, 44, None), (7, 47, None)]],
  'notes': 'v0.3 #14 HOW TO category labels: English sprites repacked in tip_00.gim, nodes resized 1:1 (no scaling) and right-aligned at x=86 like the JP'},
 {'path': 'data/ark/pause_menu/p_menu.ark', 'tex': 'data/ark/pause_menu',
  'txos': [[27, {'u': 1, 'v': 97, 'w': 30}], [22, {'u': 33, 'v': 97, 'w': 44}], [37, {'u': 79, 'v': 97, 'w': 44}], [23, {'w': 65}],
           [38, {'u': 1, 'v': 112, 'w': 4, 'h': 4}], [22, {'u': 1, 'v': 2, 'w': 86}], [37, {'u': 33, 'v': 97, 'w': 90}]],   # v0.4 headers
  'layo': [['moji_syouri', {'w': 86, 'ax': 43}], ['moji_haiboku', {'w': 90, 'ax': 45}],
           ['moji_jyouken0', {'x': 56}], ['moji_jyouken1', {'x': 56}],
           ['moji_menu_3b', {'w': 30, 'ax': 15, 'x': 'after:moji_menu_3'}], ['moji_menu_3c', {'x': 'after:moji_menu_3b'}],
           ['moji_menu_0', {'w': 65, 'ax': 32}], ['moji_view_1', {'x': 'after:moji_view_0:3'}], ['moji_view_3', {'x': 'after:moji_view_2:3'}]],
  'notes': 'Victory/Defeat cells 44px (right-aligned before "Terms"), "Battle" sprite moved out of "Resume Battle"; '
           'menu item 3 = "Full Map /" + "Battle" + "Log", each placed 4px after the drawn text of the previous one'},
 {'path': 'data/ark/vsbattle_set/taisen_0.ark', 'tex': 'data/ark/vsbattle_set',
  'txos': [[42, {'u': 33, 'w': 45}],
           # v0.3 #29 VS mode menu (order matters for the overlap check)
           [21, {'u': 62, 'w': 30}], [22, {'u': 93, 'w': 35}],
           [24, {'tex': 'taisen_02.gim', 'u': 1, 'v': 49, 'w': 47, 'h': 13}], [26, {'tex': 'taisen_02.gim', 'u': 49, 'v': 49, 'w': 60, 'h': 13}],
           # v0.4 low #12 (order matters): Weather/Terrain] into free cells, then Re-/Val into the cells they left
           [34, {'u': 1, 'v': 30, 'w': 38}], [37, {'u': 82, 'v': 16, 'w': 39}], [30, {'u': 78, 'v': 44, 'w': 24}], [32, {'u': 27, 'v': 58, 'w': 28}]],
  'layo': [['regul_kou0_04', {'spr': 29, 'w': 24, 'ax': 12}],
           ['regul_kou0_08', {'w': 38, 'ax': 19}], ['regul_kou0_13', {'w': 39, 'ax': 19}], ['regul_kou0_20', {'w': 24, 'ax': 12}],
           ['regul_kou0_06', {'w': 28, 'ax': 14}], ['regul_kou1_07', {'w': 28, 'ax': 14}],
           ['rule_font_0', {'w': 30, 'ax': 15, 'x': 56}], ['rule_font_2', {'w': 30, 'ax': 15, 'x': 56}], ['rule_font_5', {'w': 30, 'ax': 15, 'x': 56}],
           ['rule_font_1', {'w': 35, 'ax': 17, 'x': 22}], ['rule_font_4', {'w': 47, 'ax': 23, 'x': 10}],
           ['rule_font_3', {'x': 6}], ['rule_font_6', {'w': 60, 'ax': 30, 'x': 26}],
           ['regul_kou0_01', {'x': 1}], ['regul_kou1_00', {'w': 45, 'ax': 22, 'x': 1}],
           # v0.6.1 #11: first word of every regulation row starts its ink at x=2 (tools/img/ink_left.py); I-Field was x 6 for the JP
           # full-width '\uff29', SP Gauge/Custom Parts/Auto 1-2 px in; BGM (original art) 3 -> 2
           ['regul_kou1_08', {'x': 1}], ['regul_kou1_09', {'x': 1}], ['regul_kou1_10', {'x': 1}], ['regul_kou1_14', {'x': 1}],
           ['regul_kou1_15', {'x': 1}], ['regul_kou0_07', {'x': 1}], ['regul_kou0_18', {'x': 1}], ['regul_kou0_23', {'x': 2}]] + [[n, {'x': 'after:%s:%d' % (p, g)}] for n, p, g in [
      ('regul_kou0_00', 'regul_kou0_01', 3), ('regul_kou0_03', 'regul_kou0_02', 3), ('regul_kou0_05', 'regul_kou0_04', 3),
      ('regul_kou0_06', 'regul_kou0_05', 2), ('regul_kou0_11', 'regul_kou0_10', 3), ('regul_kou0_12', 'regul_kou0_11', 3),
      ('regul_kou0_13', 'regul_kou0_12', 0), ('regul_kou0_15', 'regul_kou0_14', 3), ('regul_kou0_16', 'regul_kou0_15', 3),
      ('regul_kou0_17', 'regul_kou0_16', 0), ('regul_kou0_21', 'regul_kou0_20', 0), ('regul_kou0_22', 'regul_kou0_21', 3),
      ('regul_kou1_01', 'regul_kou1_00', 3), ('regul_kou1_04', 'regul_kou1_03', 3), ('regul_kou1_06', 'regul_kou1_05', 3),
      ('regul_kou1_07', 'regul_kou1_06', 2), ('regul_kou1_11', 'regul_kou1_10', 3), ('regul_kou1_13', 'regul_kou1_12', 3)]],
  'notes': 'MS\u30e9\u30f3\u30af sprite 42 shared its first glyph (M) with the BGM sprite: moved to u=32 w=46 (node w too); regulation rows: \u6642\u9593 moved before \u5236\u9650 ("Time Limit"); every composite row packed so each word follows the drawn '
           'text of the previous one (JP glyph cells had fixed widths)'},
 {'path': 'data/ark/shop/shop.ark', 'tex': 'data/ark/shop',
  'txos': [[75, {'w': 30}], [76, {'u': 31, 'v': 40, 'w': 31}], [78, {'u': 31, 'w': 31}], [77, {'u': 1, 'v': 54, 'w': 30}], [79, {'w': 61}],
           [110, {'w': 25}], [122, {'w': 40}], [123, {'w': 40}], [124, {'w': 40}], [127, {'w': 24}], [128, {'u': 81, 'w': 47}], [107, {'w': 22}]],   # 127 = blank \u8a08\u753b piece: 1 px gutter before 'Skill Name' (texture filter bleed)   # v0.6.1 #8/#9   # v0.4 low #29: Skills 'Limit' header in group 'col' (was 20 px cell shared with 'Notes' -> smaller)
  'layo': [['moji_menu_1', {'w': 30, 'ax': 15, 'x': 36}], ['moji_menu_2', {'w': 31, 'ax': 15, 'x': 35}], ['moji_menu_3', {'w': 30, 'ax': 15, 'x': 36}],
           ['moji_menu_4', {'w': 31, 'ax': 15, 'x': 35}], ['moji_menu_5', {'w': 61, 'ax': 30, 'x': 5}], ['plate_skill_5', {'w': 25, 'ax': 12}], ['plate_skill_3', {'w': 47}], ['plate_tit_3', {'w': 22, 'ax': 11}],
           ['tag_tit_moji_0', {'w': 40, 'ax': 20, 'x': 20}], ['tag_tit_moji_1', {'w': 40, 'ax': 20, 'x': 100}], ['tag_tit_moji_2', {'w': 40, 'ax': 20, 'x': 180}]] + [['plate_pltst_%d' % n, {'x': 28}] for n in (20, 22, 24, 26, 28)] + [['plate_pltst_%d' % n, {'x': 129}] for n in (30, 32, 34, 36, 38)],
  'notes': 'pilot stat 2nd-kanji tiles moved 3px left so the two 14px tiles form one 28px word'},
]
