# HOW TO pages tip03_*: SITUATIONS (Noel / Hoa / Miyu)
import copy
from common import hdr
from tables import cell, lab, keyrow
import pages_00
PAGES = []
def P(page, regions, **kw):
    d = dict(page=page, regions=regions); d.update(kw); PAGES.append(d)
S = 'situation'
TYPEA = dict(id='typea', erase=[236,203,367,216], box=[236,203,366,216], style='label', align='center', pol='dark',
             jp='sha1:d87ba64551fed8a799fe24a45e0bf025374e9fe5', en="*With Control TYPE A")

P('tip03_00_00', hdr('sha1:3f33f959237ec3ee86b123e96ac5d806d94e64d8', "About Situations", S, 'noel') + [
 dict(id='p1', erase=[16,57,358,117], box=[22,57,354,117],
  jp='sha1:7e0d797a96f71a8d008ea18d32e15786cb2eb73d',
  en='In Gundam Assault Survive, the missions you sortie on are called "Situations." Many Situations contain several areas, and even within the same Situation, events can unfold in many different ways depending on what your squad does.'),
 dict(id='check', seed=[349,148], keep=[[0,136,371,148]], pad=[10,6,8,2],
  jp='sha1:f659bfd491710ef0ec335f8372761572eebb4aec',
  en="Only a few Situations are open at first, but as you clear the Situations of each era, more and more become available."),
])

P('tip03_01_00', hdr('sha1:5d6a312c0cb8920e704d49c6f8914d97946111cb', "U.C. and Another", S, 'noel') + [
 dict(id='p1', seed=[40,58], pad=[6,2,6,2], align='center',
  jp='sha1:de0d9811dd034d0e15a1d33b34ceabe5e0d8efb1',
  en="Situations play out a little differently in the Universal Century (U.C.) than in SEED and 00 (Another)."),
 dict(id='uc', erase=[[20,105,322,121],[20,121,268,147]], pol='light', thr=45, box=[22,104,300,148], ink=[250,250,250],
  jp='sha1:b72ae9a9f2dcb8166dae7e6f18fc79962a3ef784',
  en="In U.C. Situations, you basically play with custom pilots. As you progress, guest pilots become available too."),
 dict(id='an', erase=[[20,170,350,186],[20,186,298,203]], pol='light', thr=45, box=[22,167,300,204], ink=[250,250,250],
  jp='sha1:d8c9d186836b1963b3ae0bda4c5375f4ce1d4424',
  en="In Another Situations, only guest pilots can be used, and each Situation has a fixed squad lineup."),
], notes='sha1:e823d32ab1845f96508bb720f478dc3bbc649f84')

P('tip03_02_00', hdr('sha1:70f4015d946755c41f9fdd081e2b61ae93c91d52', "About Maps and Movement", S, 'hoa') + [
 dict(id='p1', seed=[8,60], pad=[8,3,6,3],
  jp='sha1:8bc3fdccb61e8f8439b863e7c8cdd9d9625f3b17',
  en="Next, I'll explain the features of the maps. It's worth knowing when carrying out missions, so please listen carefully."),
 dict(id='p2', seed=[116,114], pad=[8,3,6,3],
  jp='sha1:c440b80f73653b9084c3fff2803525cc847cdf04',
  en="The missions you'll sortie on, Captain, come in all sizes. The larger the mission, the wider the battlefield. During a mission, you'll be moving back and forth between several areas."),
])

P('tip03_02_01', hdr('sha1:70f4015d946755c41f9fdd081e2b61ae93c91d52', "About Maps and Movement", S, 'hoa') + [
 dict(id='p1', erase=[12,59,360,117], box=[16,59,356,117],
  jp='sha1:aa2bd9b813ac481455a0ff7bfb1882563a2e8a40',
  en="That's where Area Exit Points come in. To move between areas, lock on to one of these points and approach it to move to the next area. Locking on to an Area Exit Point works a little differently, though."),
 dict(id='bar', erase=[14,120,217,137], mode='rows', box=[16,119,216,138], style='head', align='center', ink=[255,255,255],
  jp='sha1:49b76da7c0bc914d997f0b5c5f5f6e06d8a51192', en="Hold [[L]] and press [[R]]"),
 dict(id='p2', erase=[12,140,225,206], box=[14,140,224,206],
  jp='sha1:509dc822f03c9dca2f9a3f74e0f6e8d430e4ea62',
  en="That locks on to the Area Exit Point. It's a vital move for carrying out your missions, so don't forget it, okay?"),
 dict(id='typea', erase=[231,203,368,218], box=[233,204,367,217], style='tiny', align='center', pol='dark',
      jp='sha1:d87ba64551fed8a799fe24a45e0bf025374e9fe5', en="*With Control TYPE A"),
 dict(id='lbl', erase=[248,192,348,204], mode='rows', box=[247,191,349,205], style='head', align='center', ink=[255,255,255],
  jp='sha1:dca7f6952032bd0d4df2a1c257dac3f1c991326c', en="Area Exit Point"),
], imgs={'L': ['c',16,128,40], 'R': ['c',152,128,40]})

P('tip03_03_00', hdr('sha1:583c535a15feb1341835b40814a79ce0b8880482', "An Ever-Changing Battle", S, 'hoa') + [
 dict(id='p1', seed=[8,58], pad=[8,3,6,3],
  jp='sha1:b9a8823d7c8c2ec1fd08c5c0d27cf9782b08749f',
  en='In large missions, it\'s not unusual for fighting to break out in several areas at once. What matters most then is "keeping a clear picture of the battle."'),
 dict(id='band', erase=[40,96,340,125], pol='light', thr=24, box=[40,95,340,126], align='center', ink=[255,255,255],
  jp='sha1:4414b241036db74d9994d1b05db5939ac7bac297',
  en="How are forces deployed in each area?\nAre any friendly units in trouble...?"),
 dict(id='p2', seed=[8,134], keep=[[0,0,371,131]], pad=[8,3,6,3],
  jp='sha1:ba096c86f7f0a67839107209562a3e2212134f3f',
  en="It's no exaggeration to say that reading the flow of battle and judging exactly what you should be doing right now is what leads a mission to success.\n\nComplete a mission with the right moves and you can expect a bonus reward, too. Good luck, Captain!"),
])

P('tip03_04_00', hdr('sha1:b3a5b72b91d023ed47db8828d40409521071ede3', "Attack and Defense Targets", S, 'hoa') + [
 dict(id='p1', seed=[8,58], pad=[6,1,6,1], align='center',
  jp='sha1:65a5dd27f6e69fd0b8885cd59ffbdac0330bc780',
  en="Some missions set Attack Targets and Defense Targets."),
 dict(id='atk', erase=[42,89,332,105], period=1, pol='light', lines_ok=False, box=[40,88,334,106], align='center', ink=[255,255,255],
  jp='sha1:b055eb2c1d4e23037e01255a9a51a0bcd5b2d154', en="Attack Targets are what you should destroy first in a mission."),
 dict(id='def', erase=[42,115,332,131], period=1, pol='light', lines_ok=False, box=[40,114,334,131], align='center', ink=[255,255,255],
  jp='sha1:1be98ceb727e6300f0a868d947b74a881fe66a5c', en="Defense Targets, in contrast, are what you should protect first."),
 dict(id='p2', seed=[12,146], pad=[10,3,8,3],
  jp='sha1:f61f3f24eea591912e3b6f3a22ed8e278979a2cb',
  en="If some Defense Targets are destroyed, the mission fails on the spot. Don't get so caught up chasing enemies that you suddenly find your Defense Target about to fall! Keep a close eye on its HP."),
])

P('tip03_05_00', hdr('sha1:bbbf99bf6705293dfbc0b3c9c090602d7f7710df', "Supply Points", S, 'hoa') + [
 dict(id='p1', seed=[10,54], only_text=True, keep=[[203,54,356,148],[176,148,212,184]], clear=[[212,156,220,174]], mode='none', box=[14,57,201,146], valign='top',
  jp='sha1:5a64f39dbf5b54baa2a67b77c1cddbed3c5e32cd',
  en="In most battles, a friendly supply unit sorties with you. Depending on the battlefield, it may be stationed at a battleship, a command HQ and so on. They wait behind the front line and are reliable allies who quickly repair damaged units."),
 dict(id='p2a', mode='none', box=[14,156,174,174], align='right',
  jp='sha1:233938d36425f8db077a8def0e256fa8402ca7a9', en="When locked on, supply points show"),
 dict(id='p2b', mode='none', box=[219,156,358,174],
  jp='sha1:07110060f7a083025c3a03af8f47afd02d2cd59e', en="as this mark."),
 dict(id='p3', mode='none', box=[14,183,358,208],
  jp='sha1:e411ecd27e157da91a6e5a8ce12aa1a61951ad6d',
  en="To get a damaged MS repaired, just lock on to a supply point and approach it."),
 dict(id='lbl', erase=[292,74,346,87], pol='light', box=[290,73,350,88], style='label', align='center', ink=[255,255,255],
  jp='sha1:bbbf99bf6705293dfbc0b3c9c090602d7f7710df', en="Supply Point"),
])

for src in pages_00.PAGES:
    if src['page'] in ('tip00_06_00', 'tip00_06_01'):
        d = copy.deepcopy(src); d['page'] = src['page'].replace('tip00', 'tip03')
        d['notes'] = 'Same text as %s (that page is a duplicate in the PILOTS section).' % src['page']
        PAGES.append(d)

INDIC = [('sha1:e03dc363e493708c261882443e1765f67f534c73',"Time"),('sha1:d8f69a84dcf642408d751930ff11321186711d81',"Full Map"),('sha1:d6a275b81e78a032adf82797ebf6e503c39f2ea8',"Weapons"),('sha1:24fc28a4f67597fb03585ecae48b3452058be9c8',"Thruster Gauge"),
         ('sha1:a688607fcc0bb577ee5ffc2e79bc5de40d3856c7',"Target HP Gauge"),('sha1:65844d20f8647b16e8281ac971f2287b8bbd8e9e',"Radar"),('sha1:fb1e40eb986649d504e233379f7c0f3f17eafec6',"HP/SP Gauge")]
P('tip03_07_00', hdr('sha1:52a6a458c3e93cefe75aa86b71645d83c134796e', "About the Battle Display", S, 'miyu') + [
 dict(id='p1', erase=[30,58,345,90], box=[30,58,345,90], align='center',
  jp='sha1:b9a23738e779f3544192f7ae00d38fdb6b6c8575',
  en="Do you understand how Situations work now?\nNext, I'll explain the indicators shown during battle."),
 dict(id='p2', erase=[6,92,142,104], box=[6,91,142,104], style='small',
  jp='sha1:9f1c2ac395e35d969c80998bf61b6a78d737d877', en="First, take a look at this screen."),
] + [cell('i%d' % i, [29, 104 + 14 * i, 112, 117 + 14 * i], jp, en, style='small') for i, (jp, en) in enumerate(INDIC)])

P('tip03_07_01', hdr('sha1:52a6a458c3e93cefe75aa86b71645d83c134796e', "About the Battle Display", S, 'miyu') + [
 lab('k1', [28,58], 'sha1:e03dc363e493708c261882443e1765f67f534c73', "Time"),
 lab('k2', [28,90], 'sha1:d8f69a84dcf642408d751930ff11321186711d81', "Full Map"),
 lab('k3', [28,136], 'sha1:d6a275b81e78a032adf82797ebf6e503c39f2ea8', "Weapons", tag_w=56),
 dict(id='bg', seed=[8,54], only_text=True, keep_tags=['k1','k2','k3'], keep=[[12,57,24,70],[12,89,24,102],[12,135,24,148]]),
 dict(id='b1', mode='none', box=[14,0,358,86], after='k1',
  jp='sha1:d0283d5642497db599d6a00ba769af0f0afc2985',
  en="The mission's time limit. If you don't meet the clear conditions in time, the mission fails."),
 dict(id='b2', mode='none', box=[14,0,358,131], after='k2',
  jp='sha1:bfaaed7b2a078d8179f7c868f76f84508b1985ed',
  en="A map showing how the areas connect and how the battle stands. The yellow and red dots at the top left of each area show how many allies and enemies are there."),
 dict(id='b3', mode='none', box=[14,0,358,206], after='k3',
  jp='sha1:b21236bd3e0624214568002e50103d86e988c7c4',
  en="Weapon status: weapon name, ammo left, shield durability and so on. There are three types of weapons:\nB (BEAM): beam weapons.\nS (SOLID): physical weapons.\nBS (BEAM & SOLID): weapons with both beam and physical traits."),
])

P('tip03_07_02', hdr('sha1:52a6a458c3e93cefe75aa86b71645d83c134796e', "About the Battle Display", S, 'miyu') + [
 lab('k4', [28,58], 'sha1:24fc28a4f67597fb03585ecae48b3452058be9c8', "Thruster Gauge"),
 lab('k5', [28,77], 'sha1:a688607fcc0bb577ee5ffc2e79bc5de40d3856c7', "Target HP Gauge", tag_w=94),
 lab('k6', [28,108], 'sha1:65844d20f8647b16e8281ac971f2287b8bbd8e9e', "Radar"),
 lab('k7', [28,152], 'sha1:fb1e40eb986649d504e233379f7c0f3f17eafec6', "HP/SP Gauge"),
 dict(id='bg', seed=[10,54], only_text=True, keep_tags=['k4','k5','k6','k7'], keep=[[12,57,24,70],[12,76,24,89],[12,107,24,120],[12,151,24,164]], clear=[[12,121,250,133]]),
 dict(id='b4', mode='none', box=[14,0,358,72], after='k4', jp='sha1:2f13a8d0ba058f4fee4ab73697766c0052e73944', en="Shows how much thruster power is used."),
 dict(id='b5', mode='none', box=[14,0,358,103], after='k5',
  jp='sha1:65dc91933eeb47c1f170d40387fc35b5376960d5',
  en="Shows the HP left on Attack and Defense Targets: red gauges are Attack Targets, green ones are Defense Targets."),
 dict(id='b6', mode='none', box=[14,0,358,147], after='k6',
  jp='sha1:375377657b872a26949e91abb34bb18295a5fc9a',
  en="Radar showing your surroundings: [[tri]] is you, [[cy]] wingmen, [[rd]] enemies, [[yl]] area exits and [[s]] supply points. MA, battleships and so on have their own markers."),
 dict(id='b7', mode='none', box=[14,0,358,192], after='k7',
  jp='sha1:61a0d68318e3c1856a18563732aeaba666d4823b',
  en="Your gauge is in the center, your partners' are on the left and right. Units with an I-field or PS armor show its remaining gauge under the HP gauge."),
], imgs={'tri': [16,123,9,9], 'cy': [68,124,8,8], 'rd': [119,124,8,8], 'yl': [158,124,8,8], 's': [240,122,8,10]})

P('tip03_08_00', hdr('sha1:2e68cb42ae280395ac5eb13519a40f376e62c6c2', "About Wingmen", S, 'miyu') + [
 dict(id='p1', seed=[32,54], pad=[6,1,6,1], align='center',
  jp='sha1:ab55a95324f39be90530724373ba4bf18213e19e', en="During battle, you can give orders to your wingmen."),
 dict(id='left', seed=[8,104], pad=[5,2,6,2], ink=[255,255,255], style='small',
  jp='sha1:892fd8fa94952c902e8081e656b55c97f08305b9',
  en="Press SELECT in battle to bring up the display on the right at the bottom of the screen."),
 dict(id='g', erase=[89,171,184,182], mode='rows', pol='light', box=[88,169,184,183], style='head', align='center', ink=[255,255,255],
  jp='sha1:e22584eb4393f373b5eb605d47b74dc98b6403b4', en="D-pad: Unit 2"),
 dict(id='b', erase=[254,171,336,182], mode='rows', pol='light', box=[253,169,338,183], style='head', align='center', ink=[255,255,255],
  jp='sha1:0b3f53a3839e9c5ad2e04c41e4d422f9e964e57c', en="Buttons: Unit 3"),
 dict(id='ni', erase=[338,168,356,186], pol='dark', jp='sha1:de3d1ecc94b26d28bd45867befbe1829eca34dbc', en=""),
 dict(id='ten', erase=[185,172,199,186], pol='dark', jp='sha1:611e057fbc79e7c201215ba87b43c4d78eb63dab', en=""),
 dict(id='p2', erase=[60,186,300,204], box=[60,185,320,205], align='center',
  jp='sha1:4e42dd6fd71ce520507f91c3319d523197cc2a27', en="Give orders to each wingman this way."),
])

ORD = [('sha1:110a8f20ad6ce6a3d32b749d0db9f77c991f9d3d',"Orders melee-focused action."),('sha1:854630445f0ee3368a98cdad2b1bae79ede79dcb',"Orders shooting-focused action."),
       ('sha1:8ae6ca33990df2e4ff0686e0ba546db8c6daf32e',"Orders defensive, evasive action."),('sha1:b04a215d70cbd9bafec4aa7da2c3f23c11be486c',"Orders the use of SP attacks.")]
P('tip03_08_01', hdr('sha1:2e68cb42ae280395ac5eb13519a40f376e62c6c2', "About Wingmen", S, 'miyu') + [
 dict(id='p1', seed=[12,58], pad=[8,2,8,2],
  jp='sha1:85e1f20c62f2eec38023b165e57bf22d17721105',
  en="Orders you give your wingmen are always shown next to their HP bars. The orders are as follows."),
] + [cell('o%d' % i, [57, 96 + 14 * i, 243, 110 + 14 * i], jp, en, pol='light', ink=[255,255,255], style='small') for i, (jp, en) in enumerate(ORD)] + [
 dict(id='p2', seed=[8,160], pad=[8,2,8,2],
  jp='sha1:ebf200385a38a2bfee2b4b1ef621239c5c4fd43b',
  en="Wingmen won't use SPA unless their SP gauge is full. While you're locked on to a supply point, [[grp]] changes to [[rep]], letting you send wingmen off to be repaired."),
], imgs={'grp': [204,178,38,12], 'rep': [269,178,38,12]})

P('tip03_09_00', hdr('sha1:56527e5fbf4385565d1b2667fe2c0c7425e718ef', "About Reviving Wingmen", S, 'miyu') + [
 dict(id='p1', seed=[8,56], only_text=True, pad=[8,3,8,3],
  jp='sha1:2bdeb5fb2b3060844d07761c82fec70cb9418960',
  en="Wingmen wrecked during a mission can be revived by rescuing them. Just lock on to the downed wingman and touch it. It's only first aid, though, so they get back very little HP.\n\nThe leader's unit, on the other hand, is the heart of the squad. Once that core is lost, the squad falls apart and is forced to retreat. In other words, the moment the leader's unit is shot down, the mission fails.\n\nNot being allowed to fall even once is a harsh position, but whether you can carry that heavy responsibility is the true test of a squad leader. I'm counting on you to shine, Captain."),
])

PAUSE = [([12,87],None,'sha1:646652ef39fba3c64e65e129235a19c8c7f44f36',"Victory/Defeat Terms",[63,86,362,99],'sha1:0a74479579e58e089a8fb66f801c908225d2a8b8',"Check the conditions for mission success and failure.",110),
         ([12,101],None,'sha1:987873efa5444259a24a5a549a88461d2e87652f',"Resume Battle",[72,100,362,113],'sha1:c593f6befa9b33c38b1c9ec015e6014e5d076ab6',"Resumes the mission.",80),
         ([12,115],None,'sha1:7a1e4e60ac312979d1249dd4ea9ae49dcb4a70e6',"Camera View",[63,114,362,127],'sha1:6d08d6147751e2baae87a068a624285088260761',"Switches between the cockpit view and the normal view.",72),
         ([12,129],None,'sha1:89edca5a8227767e83867a28af405e2f60de3a39',"Change BGM",[11,128,362,154],'sha1:076318a4596d188ae1958a4f5ea0d85414efccb2',"If you've customized the BGM with Custom Sound beforehand, you can choose any track you like.",70),
         ([12,156],None,'sha1:5985594b6dff659fa2798196e6789a735052dbe0',"Full Map / Battle Log",[11,155,362,181],'sha1:4caf7d318441af4a4bbd430d48aac4fb3e2800aa',"Check the full map and the orders issued during the mission.",None),
         ([12,183],None,'sha1:56a2816c52a92f03be4c95d94e7bab3dc8883362',"Abort Mission",[11,182,362,208],'sha1:2a64bebf81020d6d023e70ce8dd444a864beb5d5',"Quits the mission and returns to the main menu. Results from an aborted mission aren't added to your battle record.",76)]
P('tip03_10_00', hdr('sha1:602dbaf6d0ceb0dfb42ca75cb8ae9d655449c427', "About the Pause Menu", S, 'miyu') + [
 dict(id='p1', seed=[12,58], pad=[6,1,6,1], align='center',
  jp='sha1:83052979762801ec3c49a22e37b9a69715312c3c', en="Press the START button during a mission to bring up the pause menu."),
] + sum([keyrow(i, ks, kj, ke, c, vj, ve, tw, style='small') for i, (ks, _, kj, ke, c, vj, ve, tw) in enumerate(PAUSE)], []))

BON = [([34,101],'sha1:950f83808229c7c42f51af105be56b1a8886c70e',"Clear Bonus",[114,100,338,112],'sha1:3a8c6dc24709e295dc858ed04eee6e42bc2e9b65',"Reward for completing the mission.",None),
       ([34,114],'sha1:a23ae6892ac11169cc1e2145284f55bb29b5586e',"Time Bonus",[114,113,338,125],'sha1:7e49f74cc83983e0177f9380426ed9c12bac1668',"Reward based on the time remaining.",None),
       ([34,127],'sha1:563ee2fa922588600bc5a74b59097396db7f1f8d',"HP Bonus",[103,126,338,138],'sha1:c9b36ee8766d94c3b9e2ac2433ff6d512e3f43ce',"Reward based on your remaining HP.",None),
       ([34,140],'sha1:289f85ea48d8f70113816209513baf3cf2b463f8',"Assist Bonus",[33,139,338,164],'sha1:22acc6cefb3729f9d1498b203581d11e0fb057ac',"Reward based on how much you contributed. The more enemy HP you whittle down, the bigger it gets.",None),
       ([34,166],'sha1:bbd9ce16f2acba4c229692a84b41db3e252342ff',"Special Bonus",[137,165,338,177],'sha1:5546fdad4662e6119ae063b85bd375d62e23585d',"An extra reward set for each mission.",None),
       ([34,179],'sha1:0b3890a33537481a8abdd9c80d400a9a62bd5f94',"MS Bonus",[103,178,338,190],'sha1:3b1809bf6ae550049b05222bad220632fcac9d14',"Reward for the enemy units you shoot down.",None)]
P('tip03_11_00', hdr('sha1:f22261cfe3ba40a12f0dee8c81a6afeab684428d', "About Mission Results", S, 'miyu') + [
 dict(id='p1', seed=[46,58], pad=[6,2,6,2], align='center',
  jp='sha1:b6cc9448e4ba6be978a8291c72aab48b3a24637e',
  en="At the end of a mission, you're rewarded according to your performance. The breakdown is as follows."),
] + sum([keyrow(i, ks, kj, ke, c, vj, ve, tw, style='small', lh=12) for i, (ks, kj, ke, c, vj, ve, tw) in enumerate(BON)], []))

P('tip03_11_01', hdr('sha1:f22261cfe3ba40a12f0dee8c81a6afeab684428d', "About Mission Results", S, 'miyu') + [
 dict(id='p1', seed=[16,58], pad=[10,3,8,3],
  jp='sha1:f682be365d2c426a402177f6e1b1bc6fdda791da',
  en="Your final G is the total of these bonuses multiplied by an adjustment based on your unit's rank and tuning. In other words, the weaker and less tuned the unit you sortie in, the higher your G multiplier."),
 dict(id='check', seed=[90,126], keep=[[0,118,371,133]], pad=[10,5,8,1],
  jp='sha1:631526f20d9dfeaf044a175b7dbfcbf5c6af7977',
  en="That said, pushing too hard and getting shot down gets you nothing. Plan your sorties to match your skill."),
 dict(id='p3', seed=[26,172], pad=[8,2,8,2],
  jp='sha1:cb6f0605b4b2307e3701d8b71e3a9c882c22f317',
  en="High scores for each mission are also recorded on the Situation select screen."),
])
