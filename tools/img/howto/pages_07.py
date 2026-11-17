# HOW TO pages tip07_*: TACTICS (Maureen Kitamura / Yuki Nakasato)
from common import hdr
from tables import cell, lab
PAGES = []
def P(page, regions, **kw):
    d = dict(page=page, regions=regions); d.update(kw); PAGES.append(d)
T = 'tac'
TYPEA = dict(id='typea', erase=[229,204,369,217], mode='rows', box=[233,204,367,217], style='label', align='center', pol='dark',
             jp='sha1:d87ba64551fed8a799fe24a45e0bf025374e9fe5', en="*With Control TYPE A")
def key(id, seed, jp, en, **kw):     # dark key tag with white text
    d = lab(id, seed, jp, en, ink=[255,255,255]); d.update(kw); return d
def val(id, erase, box, jp, en, **kw):
    d = dict(id=id, erase=erase, box=box, jp=jp, en=en, pol='dark', period=1, lines_ok=False); d.update(kw); return d

P('tip07_00_00', hdr('sha1:d285f346ed55fc24f72203b4b092dd37a96adfef', "Combat Tactics", T, 'maureen') + [
 dict(id='p1', seed=[30,56], pad=[6,1,6,1], align='center',
  jp='sha1:31e54a12875628207feb2c02c75bf110621e146e', en="From here on, Maureen Kitamura is back to keep you company!"),
 dict(id='p2', seed=[18,88], only_text=True, thr=30, pad=[12,4,10,4],
  jp='sha1:7642cc2d3e2da14066680e83b57258c59f08a26b',
  en="Here I'll explain how to control MS, MA and other units.\n\nNew squad leaders, of course, but veterans too, please listen in for a refresher."),
 dict(id='p3', erase=[60,186,300,203], pol='light', box=[40,184,302,205], align='right', ink=[255,255,255],
  jp='sha1:8b23eca041f75d587ebd4458dcc9b27eeb1318b9', en="Let's start with the basic moves."),
])

P('tip07_01_00', hdr('sha1:fb1cfa423952dd2dcc1c439c97411190ac107a31', "Movement Controls", T, 'maureen') + [
 dict(id='p1', seed=[42,58], pad=[6,2,6,2], align='center',
  jp='sha1:3eacc10d699e52c2cfea78821e19de2c3195ca94',
  en="First, how MS and MA move. I've made a list,\nso read it carefully and memorize it!"),
 key('k0', [16,100], 'sha1:c6f9d2c8aa41c245d9731dea08af86c5ffc1125e', "Move/Step"),
 val('v0', [116,100,354,125], [119,99,353,126], 'sha1:b8c31b178069942ff58a843f02dc8f63e5477a23',
     "Move with the D-pad. Quickly press the same direction twice to step."),
 key('k1', [16,134], 'sha1:aa1cc068c9f65f9cac6ffddcb321e605b62c32fe', "Dash"),
 val('v1', [64,134,354,169], [67,133,353,170], 'sha1:bb60807a5539a3769478ac0216ffa3f7c7321302',
     "Keep holding the D-pad at the end of a step to dash. Press another direction while dashing to change course slightly."),
 key('k2', [16,178], 'sha1:72846f25bfe6572a9d549d92a9b1c72f0d38ca26', "Jump"),
 val('v2', [64,178,354,203], [67,177,353,203], 'sha1:21db981bc62ab8837d2ea31dd7801282247efe03',
     "Press the [[x]] button to jump. You can also step and dash in midair."),
 TYPEA,
], imgs={'x': [69,179,14,14]})

P('tip07_01_01', hdr('sha1:fb1cfa423952dd2dcc1c439c97411190ac107a31', "Movement Controls", T, 'maureen') + [
 key('k0', [14,55], 'sha1:bf4d7fdacd9a83cc96446e61c46188a8983ee967', "Multi-Jump"),
 val('v0', [112,55,360,79], [115,54,359,80], 'sha1:b28cc44cc9e5d42ebf8c3e607a67c1af6cda5bd0',
     "Press the [[x]] button again during an air dash to jump again."),
 key('k1', [14,85], 'sha1:0f7a1304adb38ee74a097310fcc21fa3f7f92017', "Quick Rise/Drop"),
 val('v1', [112,85,360,111], [115,84,359,112], 'sha1:cf5dc297622d02341e50446ece47ca3da41e9bbb',
     "Hold the [[L]] button and quickly press Up or Down twice to make your unit rise or drop rapidly."),
 dict(id='bg', seed=[20,118], only_text=True, keep=[[46,134,174,161],[174,142,192,156]]),
 dict(id='b1', mode='none', box=[30,119,350,134], jp='sha1:7e1f5d4ca35d6ef67d0abaf8cbccb5dd8662708b', en="Dashing and jumping use up the thruster gauge."),
 dict(id='b2', mode='none', box=[194,141,352,157], jp='sha1:2410777e7f4ef736b2aa15030349fb14f06b3936', en="This is the thruster gauge."),
 dict(id='b3', mode='none', box=[30,159,350,203],
  jp='sha1:4a194fe8f705b8c4814bf923c99e1942e5108957',
  en="If the gauge runs out, even mid-dash, you're forced back to normal movement. But don't worry: thrusters recover on their own while you're not using them."),
 TYPEA,
], imgs={'x': [227,55,14,14], 'L': [116,85,28,14]})

P('tip07_02_00', hdr('sha1:5d6ebc9016a52180073abd8a56091f39354d4e9b', "Guard", T, 'maureen') + [
 key('k0', [14,55], 'sha1:5d6ebc9016a52180073abd8a56091f39354d4e9b', "Guard"),
 val('v0', [58,55,356,81], [62,54,354,81], 'sha1:2778901e44ac24e51b4b8659700a411325882f48',
     "Press [[L]] to guard. You can guard while dashing or jumping, and even move while guarding.", keep=[]),
 dict(id='bg', seed=[12,88], only_text=True, keep=[[24,128,147,153],[147,136,163,153]]),
 dict(id='b1', mode='none', box=[24,88,350,129],
  jp='sha1:c2fc6cfc3b8a0c3ef08bed8028aa9836ab509f93',
  en="Units with a shield raise it to guard, deflecting any attack! But attacks that hit anywhere other than the shield can't be blocked, and shields have limited durability."),
 dict(id='b2', mode='none', box=[165,136,352,153], jp='sha1:936d244d0b0670040722f8f9971a2a57c431ceb2', en="This gauge shows the shield's durability."),
 dict(id='b3', mode='none', box=[24,152,350,166], jp='sha1:4402bb44c5a2eb88a3785efeeb4f9f0f992fc112', en="At 0, the shield is destroyed! Be careful."),
 dict(id='check', seed=[84,176], keep=[[0,166,371,180]], pad=[10,4,8,1],
  jp='sha1:ac33641d34ce235600ca6b1b8a7410e423ac3135',
  en="Units whose shield is destroyed, or that have no shield, can still reduce damage by guarding, but can't block it completely."),
 TYPEA,
], imgs={'L': [62,54,25,14]})

P('tip07_03_00', hdr('sha1:7de5a92fd4dc7f16406790ae0a3ef1a8b2314d47', "Lock-On", T, 'maureen') + [
 dict(id='p1', seed=[8,54], pad=[8,3,6,3],
  jp='sha1:bd4e53eccc746615c4e41655d19ce4a34057f604',
  en="Press the [[R]] button to lock on to a nearby enemy. Then use the analog pad left and right to switch targets."),
 dict(id='g1', erase=[274,52,357,61], mode='rows', pol='light', box=[273,50,358,63], style='label', align='center', ink=[255,255,255],
  jp='sha1:2c3d646b1a3a1bde387c96dbc14cdeb60742310f', en="Switch Target"),
 dict(id='g2', erase=[274,92,357,102], mode='rows', pol='light', box=[273,90,358,104], style='label', align='center', ink=[255,255,255],
  jp='sha1:bab34c9552a5591423cc7893a1677a1f8279a9b4', en="Switch Category"),
 dict(id='p2', seed=[6,110], pad=[6,2,6,2], ink=[255,255,255],
  jp='sha1:32aac9d0f708374a87a2562bfd51ef637f76b604',
  en="Lock-on targets are also sorted into categories. Switch categories with the analog pad up and down."),
 dict(id='p3', seed=[12,150], pad=[8,3,8,3],
  jp='sha1:f2cdfcf360d9cff6f493810fe6bbb5d4f1ce5ced',
  en="Enemy MS all around... but you want to take out the battleship behind them right now! That's when you quickly switch lock-on categories and close in on your target in one go.\n\nElegant lock-ons rule the battlefield, you could say!"),
 TYPEA,
], imgs={'R': [11,57,26,14]})

CAT = [([141,87,208,101], 'sha1:00fcf6f2cfa1ece87d4f2e0fe5725fb05192cf53', "Air Targets"), ([254,87,321,101], 'sha1:edf33f5cc4f23ad34c3c0b1d70241745fdcd54e6', "Ground Targets"),
       ([28,110,146,124], 'sha1:eece6bfe29b598385d017f57770f9fb549aa05d0', "Wingmen/Supply Points"), ([200,111,321,125], 'sha1:dca7f6952032bd0d4df2a1c257dac3f1c991326c', "Area Exit Points")]
P('tip07_03_01', hdr('sha1:7de5a92fd4dc7f16406790ae0a3ef1a8b2314d47', "Lock-On", T, 'maureen') + [
 dict(id='p1', seed=[28,54], pad=[6,1,6,1], align='center',
  jp='sha1:2f70cef1807c918a11fa82fe9579f8eb113b6e5b', en="Now let's see which categories there are."),
] + [dict(id='c%d' % i, erase=r, mode='rows', pol='light', box=[r[0], r[1] - 1, r[2], r[3] + 1], style='label', align='center', ink=[255,255,255],
          jp=j, en=e) for i, (r, j, e) in enumerate(CAT)] + [
 dict(id='bg', seed=[8,136], only_text=True, keep=[[68,156,303,176]]),
 dict(id='b1', mode='none', box=[20,137,352,155], align='center',
  jp='sha1:6cdabe7b2ce7ec18a8b6ce3034e1b2e1e1aff6ce', en="Once more: to lock on to an Area Exit Point,"),
 dict(id='bar', erase=[70,158,302,175], mode='rows', box=[70,157,302,176], style='head', align='center', ink=[255,255,255],
  jp='sha1:c003c86e859e798bd1cb36b694856f9ede5668c4', en="hold [[L]] and press [[R]]!"),
 dict(id='b3', mode='none', box=[20,177,352,196], align='center',
  jp='sha1:b20febb9f7c7d3cbfa760f8c7fa2b23b580756ff', en="It's a little unusual, but don't you ever forget it!"),
 TYPEA,
], imgs={'L': [72,159,28,14], 'R': [205,159,28,14]})

P('tip07_04_00', hdr('sha1:7e08e357641a016083ecb6917359efbb2f57c962', "Main Weapons", T, 'yuki') + [
 dict(id='p1', seed=[10,58], pad=[10,3,8,3],
  jp='sha1:83c30d7522edcda9d8f5ee7c0d3483d13d8ce5f7',
  en="I'm Yuki Nakasato, and I'll explain MS/MA attacks and special maneuvers. First, let's look at how to use main weapons."),
 key('k0', [129,117], 'sha1:7e08e357641a016083ecb6917359efbb2f57c962', "Main Weapon", tag_w=64, style='small'),
 val('v0', [176,117,243,131], [194,116,244,132], 'sha1:c8fe21259e5930df87ffde1127e8beaaddddeae1', "[[o]] Button", mode='rows', period=None),
 dict(id='check', seed=[96,144], keep=[[0,138,371,150]], pad=[12,4,8,2],
  jp='sha1:d8db2fbfa66eb4014d8a5c78b0690921a0e2fbc4',
  en="When a main weapon runs out of ammo, it automatically starts reloading and its gauge begins to fill. Once the gauge is full, you can use it again. Main weapons are never destroyed."),
 TYPEA,
], imgs={'o': [185,119,14,13]})

P('tip07_04_01', hdr('sha1:7e08e357641a016083ecb6917359efbb2f57c962', "Main Weapons", T, 'yuki') + [
 dict(id='p1', seed=[14,62], pad=[8,2,8,2],
  jp='sha1:968db82730728ee2add2a54c104bea4233a4b9fe',
  en="There are many main weapons, mostly for shooting. Units with several main weapons can switch between them freely in battle."),
 key('k0', [47,106], 'sha1:95a9e75a4c0e8a87e5a0a87ff678e718e4fdc8e3', "Switch Main Weapon"),
 val('v0', [137,106,325,120], [139,105,325,121], 'sha1:3215ffa38aae5a9ef63b87a2820addf175bb819b', "Hold [[L]] and press [[sq]]", mode='rows', period=None, align='center'),
 dict(id='sw', erase=[151,162,220,177], mode='rows', pol='light', box=[150,161,221,178], style='head', align='center', ink=[255,255,255],
  jp='sha1:50e58953fe8bf8c99436455cf619f26e2d1ba299', en="Switch"),
 TYPEA,
], imgs={'L': [140,106,27,14], 'sq': [271,107,14,14]})

P('tip07_05_00', hdr('sha1:b2d99d5e7150f5a89a472eebaf352953bb48a73c', "Melee", T, 'yuki') + [
 dict(id='p1', seed=[24,54], pad=[6,2,6,2], align='center',
  jp='sha1:73e620b6a141923f135f839188444bc3daae346c',
  en="Unlike main weapons, melee attacks have no limits such as ammo.\nYou can also mash the button to unleash combos."),
 key('k0', [123,100], 'sha1:c8d9a577c1e57bd68313423089189d1dde55a4f1', "Melee"),
 val('v0', [205,100,249,114], [205,99,249,115], 'sha1:ad905be0f23e45021df49238ec15d5454c396029', "Button", mode='rows', period=None),
 dict(id='p2', seed=[10,126], pad=[8,3,8,3],
  jp='sha1:fc55803c703d319b964009fd6f2f19d25dd65267',
  en="Attack in melee just as you start a forward dash for a dash melee attack. Close in on a downed enemy and attack in melee for a follow-up attack.\n\nGuard with good timing just before some enemy melee attacks land to deflect them. When a deflected enemy loses its balance, that's your best chance to strike. You can land a devastating blow."),
 TYPEA,
])

SUBW = [([12,155], [104,155,361,167], 'sha1:40ecbf01368d8606e9a6d664865e8bf7539d34ee', "Flares, Nets, etc.", 'sha1:757841468ab1c3c95348764d014e6e8c128eb1f5', "Stops enemy movement for a set time."),
        ([12,170], [104,170,361,180], 'sha1:ae6ac576d4267170d60100622239eca48f770c8e', "Dummy Balloons", 'sha1:0c32675472e6ececf331e1108c7ef4766b62c6ad', "Switches the enemy's lock-on target to a dummy."),
        ([12,183], [104,183,361,194], 'sha1:78842d6909e9c483a66bb141eb797723561d4684', "Flash/Smoke Shells", 'sha1:8650eb4e02919ae018accb59042511fb883854d3', "Blinds the opponent.")]
P('tip07_06_00', hdr('sha1:7b2166d8ba090a710fdfe45b29bd3983d8148d60', "Sub Weapons", T, 'yuki') + [
 key('k0', [127,62], 'sha1:7b2166d8ba090a710fdfe45b29bd3983d8148d60', "Sub Weapon", tag_w=64, style='small'),
 val('v0', [176,62,245,76], [194,61,246,77], 'sha1:538a192edb5c1310750f9861b18e7911fdfccf0b', "[[sq]] Button", mode='rows', period=None),
 dict(id='p1', seed=[22,84], pad=[10,3,8,3],
  jp='sha1:c35fef33a1e591f4bc52d8cdd9994bb3850e8a41',
  en="Many sub weapons play a supporting role, and most have a shorter range than main weapons. But use their traits well and you'll definitely gain the upper hand in battle. Let's look at some examples."),
] + sum([[key('k%d' % (i + 1), s, kj, ke, style='small'), val('v%d' % (i + 1), r, [r[0] + 3, r[1] - 1, r[2], r[3] + 1], vj, ve, style='small')]
          for i, (s, r, kj, ke, vj, ve) in enumerate(SUBW)], []) + [TYPEA],
  imgs={'sq': [185,63,14,14]})

P('tip07_07_00', hdr('sha1:975631eff49433fb300c13ed0615caeebb3a2c34', "Weapon Types", T, 'yuki') + [
 dict(id='p1', seed=[30,58], pad=[10,3,8,3],
  jp='sha1:bad6a67f6f3f28a94e3e3f132add6337246ed78d',
  en="Shooting weapons have various traits. If you understand each one and use them well, you can defeat enemies quickly, which in turn raises your chances of survival on the battlefield."),
 dict(id='tab', erase=[18,136,98,151], mode='rows', pol='light', box=[18,136,98,151], style='head', align='center', ink=[255,255,255],
  jp='sha1:9c102ec46e6f4ce95106c5d2df17c999d665ef71', en="Predictive Fire"),
 dict(id='b', erase=[[100,140,356,154],[20,154,356,184]], pol='light', box=[22,140,352,184], first=84, valign='top', ink=[255,255,255],
  jp='sha1:1f32e3aa9f3a2da06b559134a7b32d80109737cb',
  en="Hold [[o]] when shooting to track where the target is heading. Release the button to fire automatically at the predicted point. Machine-gun type weapons always use predictive fire."),
 TYPEA,
], imgs={'o': [172,142,12,12]})

P('tip07_07_01', hdr('sha1:975631eff49433fb300c13ed0615caeebb3a2c34', "Weapon Types", T, 'yuki') + [
 dict(id='tab', erase=[18,64,98,79], mode='rows', pol='light', box=[18,64,98,79], style='head', align='center', ink=[255,255,255],
  jp='sha1:f7c3a0f74866b18bb4d6a952818368ad4ad405c3', en="Artillery"),
 dict(id='b', erase=[26,84,352,206], pol='light', box=[30,85,348,205], ink=[255,255,255],
  jp='sha1:a92a60c7f692ea03a7a5bb81289385ed49470174',
  en="Artillery weapons such as cannons and crackers can be aimed: press the D-pad as you fire to vary the shot.\nLeft/Right: shifts the trajectory left or right.\nUp: lobs the shot in a high arc.\nDown: fires on a low trajectory.\n\nUsed well, they can even take out enemies behind obstacles."),
 TYPEA,
])

def darktab(jp, en, y0):      # light-on-dark section tab on the dark panels (tip07_07_*)
    return dict(id='tab', erase=[18, y0, 98, y0 + 15], mode='rows', pol='light', box=[18, y0, 98, y0 + 15], style='head',
                align='center', ink=[255,255,255], jp=jp, en=en)

P('tip07_07_02', hdr('sha1:975631eff49433fb300c13ed0615caeebb3a2c34', "Weapon Types", T, 'yuki') + [
 darktab('sha1:5103f102e2e3b61a5d71bf234b0b3ae8728dd886', "Sniping", 64),
 dict(id='b', erase=[26,82,352,128], pol='light', box=[30,82,348,128], ink=[255,255,255],
  jp='sha1:f9c40b77e6d8348e06e7b2d961d9dbbb11f48a04',
  en="Sniper rifles and other sniping weapons use manual predictive fire. With the weapon raised, move the lock-on cursor and fire once your aim is set."),
 dict(id='p2', seed=[10,150], keep=[[0,140,371,148]], pad=[10,2,8,2],
  jp='sha1:685154d291789fa2591a2459a9ead95d39c2d2a3',
  en="Moving the cursor takes a bit of a knack, but once you've mastered it, it's a powerful weapon that can shoot enemies down without getting close. Be sure to master it."),
 TYPEA,
])

P('tip07_07_03', hdr('sha1:975631eff49433fb300c13ed0615caeebb3a2c34', "Weapon Types", T, 'yuki') + [
 darktab('sha1:51a1d470f360e586d144a89d65cc9b450facc0fc', "Remote Weapons", 64),
 dict(id='b', erase=[26,82,352,140], pol='light', box=[30,82,348,140], ink=[255,255,255],
  jp='sha1:bc692b7162da4eddc4c626e5d1b84c42e91a5413',
  en="Bits, funnels, DRAGOONs and the like are weapons launched from your unit and operated remotely. Press the D-pad as you launch them to deploy them in that direction."),
] + [dict(id='d%d' % i, erase=e, pol='light', box=b, style='small', align='center', ink=[255,255,255], jp=j, en=en)
     for i, (e, b, j, en) in enumerate([([30,148,116,162],[28,147,118,163],'sha1:5e5be466b5fddc25a14130d9092c430f772a23f0',"L/R: Enemy's sides"),
                                          ([142,148,229,162],[140,147,231,163],'sha1:8ed2eef6526e0ca40b7851b77fc1fd573efc8a2a',"Up: Behind enemy"),
                                          ([253,148,340,162],[251,147,342,163],'sha1:b088eec79fd81aa2825425dd199b0ff4592d08e7',"Down: In front")])] + [
 dict(id='b2', erase=[26,170,352,186], pol='light', box=[30,169,348,187], ink=[255,255,255],
  jp='sha1:ed947ed4d853305a5f0f52529dcea64369689bef', en="To recall remote weapons, hold the button down."),
 TYPEA,
])

P('tip07_07_04', hdr('sha1:975631eff49433fb300c13ed0615caeebb3a2c34', "Weapon Types", T, 'yuki') + [
 darktab('sha1:583a7760b603a03ff49bd763208da52d1157e49a', "Sustained Beam", 64),
 dict(id='b', erase=[26,82,352,128], pol='light', box=[30,82,348,128], ink=[255,255,255],
  jp='sha1:5ef34d1d2a121f71722429b4b95446fe6b37edd1',
  en="A sustained beam keeps firing for as long as you hold the button. While it's firing, you can freely change its direction with the D-pad."),
 dict(id='p2', seed=[14,162], pad=[8,1,8,1], align='center',
  jp='sha1:10f825ee500d56f1bf4d84b379459e2ded8637cc', en="You can't move while firing, so mind your distance from enemies."),
 TYPEA,
])

P('tip07_08_00', hdr('sha1:319d55ca13e157ce2344924198548f852ec02aa8', "Carrying Supplies", T, 'yuki') + [
 dict(id='p1', seed=[26,62], pad=[14,3,10,3],
  jp='sha1:aedae3166b1b94a54d03a5cf46d4affaf9d071b5',
  en="To pick up supplies, lock on to them and approach.\nYou can't attack while carrying supplies.\nTo put them down, press the [[sq]] button."),
 TYPEA,
], imgs={'sq': [127,93,14,14]})

P('tip07_09_00', hdr('sha1:16308c6cb6effbbc33d5df456658bd005d968303', "Moving in Midair", T, 'yuki') + [
 dict(id='p1', seed=[344,56], pad=[10,2,8,2],
  jp='sha1:5adb6ac21e6b195b82882474423cf0740e8e69b1',
  en="In zero gravity and high in the sky, units handle a little differently than usual. The differences are as follows."),
 key('k0', [36,100], 'sha1:01c05e52761a3b50ce041f06d5eff5b7831fe08e', "Forward Boost"),
 val('v0', [108,99,337,114], [112,98,337,115], 'sha1:02445135455cc6aa4008ecd58d28178ff4a35e24', "Press [[x]] to fire your thrusters and move forward.", mode='rows', period=None),
 key('k1', [34,121], 'sha1:75e516c42cbe4e996e6da0fd104e17b955a43bca', "Rise, Descend"),
 val('v1', [108,120,289,135], [112,119,289,136], 'sha1:5349a2e9c8eeecea973b4818858f62e4b23ba9a5', "D-pad Up/Down during a Forward Boost", mode='rows', period=None),
 dict(id='p2', seed=[8,144], pad=[8,3,8,3],
  jp='sha1:e5ec046136989286b16ec0aec0970632dcb2104b',
  en="Also, enemies you knock back don't go down, so you can't make melee follow-up attacks.\n\nThat's all on MS/MA attacks and special maneuvers. If anything's unclear, come ask me anytime."),
 TYPEA,
], imgs={'x': [114,100,14,14]})

P('tip07_10_00', hdr('sha1:68d9510853f033df49b9e7b4b72962a4c8cd8981', "SP Gauge", T, 'hoa') + [
 dict(id='p1', seed=[48,54], pad=[6,1,6,1], align='center',
  jp='sha1:5485cd35c921d90f8cc7992d8aff1bc5cdc2a0b6', en="Now, I'll explain everything about the SP gauge."),
 dict(id='bg', seed=[8,84], only_text=True, keep=[[195,108,350,200]]),
 dict(id='b1', mode='none', box=[14,85,356,110],
  jp='sha1:b5822e5e5066354fcea890b6a10959d99c06361a',
  en="The SP (Special) gauge is what you need for charge actions, SP attacks and Hyper Mode."),
 dict(id='b2', mode='none', box=[14,124,190,184],
  jp='sha1:dcb99493036610f05e5142ed5d5255a3382d74e6',
  en="The SP gauge fills slowly over time, and a little faster when you shoot down enemies. It maxes out at 200%."),
] + [dict(id='nm%d' % i, erase=[213, y, 345, y + 11], mode='rows', pol='dark', box=[216, y - 1, 344, y + 12], style='label', ink=[30,30,30],
          jp='sha1:111a2e741cf387e0a4306d9ffaf1482072445217', en="BANDAI NAMCO") for i, y in enumerate((113, 161))])

CH = [('sha1:a9a1729c8b58e74cda943c0c04519148bc4013b1', "Charge Boost", [123,96,352,110], 'sha1:ec48e520f5e1658437f8b93b1d87362a34259287', "Hold [[L]] and press [[x]]"),
      ('sha1:9279e5f5748405c54384a33127f174135989e788', "Charge Shot", [123,113,352,127], 'sha1:2ac5b448c531f11c0881fbb2b48f5e8ad887113e', "Hold [[L]] and press [[o]]"),
      ('sha1:707e532cfc00047607b3249c98b100515056faf8', "Charge Melee", [123,145,352,159], 'sha1:158a18e614a93a4b2c3b1f40a415aaaef8048230', "Hold [[L]] and press [[tri]]"),
      ('sha1:0cf4cd1d155e3cca00047b64c7bd4c733523c6f9', "Air Charge Melee", [123,162,352,176], 'sha1:19ad346ad17136895b1ddb4ea5988b25d383db9a', "Jumping: hold [[L]] and press [[tri]]"),
      ('sha1:873329491d2d6c91d5807c441068b70cb19ddfc2', "Charge Boost Melee", [123,194,352,208], 'sha1:e70a44deaa03d1c23af4331ae2761226bd5316d0', "During a Charge Boost, press [[tri]]")]
KY = [96, 113, 145, 162, 194]
P('tip07_11_00', hdr('sha1:95a9583c6aa2912c116fb7bdd812918c424138f6', "Charge Actions", T, 'hoa') + [
 dict(id='p1', seed=[16,54], pad=[8,1,8,1],
  jp='sha1:9fae77be545abdb1f4b686801c5c3c5448dc540a',
  en="Charge actions spend 20% of the SP gauge (one notch) to boost your unit for an instant. Use them with movement, main weapons and melee."),
] + sum([[key('k%d' % i, [20, KY[i]], kj, ke, style='small'), val('v%d' % i, r, [r[0] + 3, r[1] - 1, r[2], r[3] + 1], vj, ve, mode='rows', period=None, style='small')]
          for i, (kj, ke, r, vj, ve) in enumerate(CH)], []) + [
 dict(id='n1', erase=[45,130,326,141], mode='rows', pol='light', box=[44,129,327,142], style='small', align='center', ink=[255,255,255],
  jp='sha1:afcc221ebeeda10af6d3711811c379a9ebd40d3a', en="However, it uses 40% of the gauge if your main weapon is out of ammo."),
 dict(id='n2', erase=[35,179,337,190], mode='rows', pol='light', box=[34,178,338,191], style='small', align='center', ink=[255,255,255],
  jp='sha1:fc4f4806a845977975c21d7cb65127ddfd85db89', en="Charge melee in midair works the same as Air Charge Melee."),
 TYPEA,
], imgs={'L': [125,97,24,13], 'x': [247,97,12,12], 'o': [247,114,12,12], 'tri': [247,146,12,12]},
   notes="Last row partly hidden by the TYPE A footer, as in the original.")

P('tip07_12_00', hdr('sha1:c74e5a3d28f6da405af1e60cc9f5f8aa7c1fbb08', "SP (Special) Attacks", T, 'hoa') + [
 dict(id='p1', seed=[8,58], pad=[10,4,8,4],
  jp='sha1:5b7d8250fe09f2e5af4b76136b89d72a759d7c70',
  en="Using 100% of the SP gauge unleashes a powerful SP attack. SP attacks vary from unit to unit. Some units unleash a devastating finishing blow, while special units dramatically boost their own performance. They say some units even have SP attacks that damage their own allies..."),
 key('k0', [80,168], 'sha1:0b63459934fe7bf8bc004acccccfbfbb593e2cdc', "SP Attack"),
 val('v0', [152,167,292,182], [154,166,292,183], 'sha1:340c0947b0abe8a5dd530037ef4012af8801dd7b', "[[tri]] Button + [[o]] Button", mode='rows', period=None, align='center'),
 TYPEA,
], imgs={'tri': [158,168,14,14], 'o': [232,168,14,14]})

P('tip07_13_00', hdr('sha1:4dd80005ddd8d5b5175cab7f9175abd94868b047', "Hyper Mode", T, 'hoa') + [
 dict(id='p1', erase=[12,56,358,100], box=[18,56,354,100],
  jp='sha1:7f98e5271bc94807d3e6055aac660f37cabefc1f',
  en="Hyper Mode is triggered by using 200% of the SP gauge... in other words, all of it. In Hyper Mode you're invincible for a set time, and you can chain shooting and melee attacks."),
 dict(id='bar', erase=[14,109,357,127], mode='rows', pol='light', box=[16,108,356,128], style='head', align='center', ink=[255,255,255],
  jp='sha1:8739bf021059efbc0f1bd4276f952e7b811faabe', en="Hyper Mode:  hold [[L]] and press [[tri]] + [[o]]"),
 dict(id='p2', seed=[16,136], pad=[12,3,10,3],
  jp='sha1:5d1f292cfb441f35c3eb9f53a4e209345226f9b1',
  en="It's a very powerful mode, but of course, once you've used up the SP gauge, you won't be able to charge or use SP attacks for a while. Use it at the wrong moment and you could be digging your own grave.\n\nPlan your SP gauge use carefully."),
 TYPEA,
], imgs={'L': [104,111,32,15], 'tri': [233,109,18,18], 'o': [300,109,18,18]})
