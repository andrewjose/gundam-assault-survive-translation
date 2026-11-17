# HOW TO pages tip01_*: MS/MA/SFS  (tab is already English: MS/MA/SFS)
from common import hdr
PAGES = []
def P(page, regions, **kw):
    d = dict(page=page, regions=regions); d.update(kw); PAGES.append(d)
def cell(id, r, jp, en, **kw):          # light table cell with dark text: exact rect from segments.py
    x0, y0, x1, y1 = r
    d = dict(id=id, erase=[x0 + 1, y0 + 1, x1 - 1, y1 - 1], mode='rows', box=[x0 + 5, y0, x1 - 3, y1], jp=jp, en=en, pol=kw.pop('pol', 'dark'))
    d.update(kw); return d
def lab(id, seed, jp, en, **kw):        # flat label cell / tag (repainted, white text)
    d = dict(id=id, tag=seed, tip=0, jp=jp, en=en); d.update(kw); return d
BTN = dict(style='head', align='left', pol='light')
TYPEA = dict(id='typea', erase=[236,203,367,216], box=[236,203,366,216], style='label', align='center', pol='dark',
             jp='sha1:d87ba64551fed8a799fe24a45e0bf025374e9fe5', en="*With Control TYPE A")

P('tip01_00_00', hdr('sha1:15dd15d1b1dfe97739eb66eb7fc95bb9bcf15f7e', "About MS and MA", None, 'soldier') + [
 dict(id='p1', seed=[20,56], pad=[6,1,6,1], align='center',
  jp='sha1:4a49c79ee259cfd9d2cc61e9c1b5c0a8945cd9c5',
  en="I'll be the one explaining MS and MA."),
 dict(id='p2', seed=[8,82], pad=[10,4,8,4],
  jp='sha1:21e2d1b40a85f0686a0dfb7692831f18203ab1dd',
  en="The units you can pilot come in two types: MS (mobile suits) and MA (mobile armors). MS are mainly humanoid units that walk on two legs. While MS emphasize versatility on the battlefield, MA specialize in particular roles, such as high firepower or handling special terrain. As a result, MA are generally larger than MS, and almost none of them are humanoid.\n\nMS and MA mainly differ in how they fight, as follows."),
])

P('tip01_00_01', hdr('sha1:15dd15d1b1dfe97739eb66eb7fc95bb9bcf15f7e', "About MS and MA", None, 'soldier') + [
 dict(id='ms_h', erase=[19,59,112,71], box=[24,58,140,71], style='head', pol='light', jp='sha1:d2820890c2e9dea7885a3bd75a98203f3dc34447', en="MS (Mobile Suits)"),
 dict(id='ms', erase=[11,72,360,116], box=[18,72,356,116],
  jp='sha1:4e1ec27760484c016d61225852069132ffb9053c',
  en="MS are agile and excel at fast-paced combat, switching between melee and shooting. Being smaller than MA, they can also fight effectively from behind obstacles. Some can also transform into an MA form."),
 dict(id='ma_h', erase=[19,129,112,141], box=[24,128,140,141], style='head', pol='light', jp='sha1:59972c8fb2e53081d792977686854e86badff52b', en="MA (Mobile Armors)"),
 dict(id='ma', erase=[11,142,360,186], box=[18,142,356,186],
  jp='sha1:cefb02da090a99b8258c9a6ef0aae4e91994588e',
  en="Their massive size gives them excellent defense and firepower, but in exchange they can't move nimbly and are ill-suited to cramped battlefields. They also can't carry containers."),
])

P('tip01_01_00', hdr('sha1:5fea652fdecc8826b15ffef8774b37e4abc063eb', "About Unit Size", None, 'soldier') + [
 dict(id='p1', erase=[14,56,358,86], box=[20,56,354,86],
  jp='sha1:6d34b382fee4108f4fd7fc2b613df67c125fb26e',
  en="MS and MA come in sizes from S to LL. A unit's size limits which parts it can be fitted with and which battlefields it can sortie to."),
 dict(id='p2', erase=[14,157,358,204], box=[20,157,354,204],
  jp='sha1:f2325317577e15a9d8b8d2c0eaaa20c6ad845fd3',
  en="A unit can only be fitted with parts of its own size or smaller.\n\nLL-size units can't sortie on some cramped maps, such as indoor ones."),
])

P('tip01_02_00', hdr('sha1:6006ff8c2f708f162e610d9a826b62c110b89eb0', "About Sortie Limits", None, 'soldier') + [
 dict(id='p1', seed=[38,56], pad=[8,2,8,2], align='center',
  jp='sha1:d37be4e154f79e3e2d30dd00d7579c4c7f077c0d',
  en="Now for the sortie limits other than size. There are two kinds: terrain limits and pilot limits."),
 dict(id='terrain', erase=[15,107,356,120], mode='rows', box=[18,104,354,122], pol='light',
  jp='sha1:d0a1a8b7b1bd392431e367a7cd584a474a23a50b',
  en="Terrain limits restrict which terrain a unit can sortie on."),
 dict(id='pilot', erase=[15,142,356,155], mode='rows', box=[18,139,354,157], pol='light',
  jp='sha1:13935f62fe442f90213c5d8be79fd86cf71bd623',
  en="Pilot limits restrict which units a pilot can fly, based on their traits."),
 dict(id='p2', erase=[60,181,302,200], box=[60,179,300,202], align='right', pol='light',
  jp='sha1:d8cfd8072642f6c281fcabdd27c71cd73a1fca4b', en="Let's look at each one in detail."),
])

TERR = [([10,70,91,84],[91,70,361,84],'sha1:e227e451455c2b88c9f3ec308efcf832fd63cec6',"Ground Only",'sha1:37cf4b7638aa447b3d235fca8065871a17c03a65',"Can sortie on the ground and underwater, but not in space."),
        ([10,85,91,99],[91,85,361,99],'sha1:95b2f6bcf9db9982ad1b5c0b444f0f6576c5ba60',"Space Only",'sha1:0445bff8f37775b2bb004bb7bf81ba8bf3f3c5a6',"Can sortie only in space."),
        ([10,100,91,114],[91,100,361,114],'sha1:7741cdd4dfda44e480af8e50f2a63438e3740252',"Water Only",'sha1:7b8a7baa7af3e65479e0875a24372a9040b70169',"Can sortie only underwater. Movement speed is 140%."),
        ([10,115,91,142],[91,115,361,142],'sha1:a9e5c9e843bd6fd8746fe1a4e7b5b8901a744a5c',"Amphibious",'sha1:73ccda60b2bd3d9acaab35edccd62b169b8d25cf',"Can sortie on the ground and underwater.\nMovement speed underwater is 140%."),
        ([10,143,91,157],[91,143,361,157],'sha1:18f3857b154a734dec4f2d55faa8dbe8767d6339',"Desert Type",'sha1:4df2108733635b3dcf7230384e6eabe8093a8bc8',"Movement speed in deserts is 140%."),
        ([10,158,91,172],[91,158,361,172],'sha1:60b1cfec90890fba8cf6929a1cbddd0cb77b6814',"Cold Districts",'sha1:7b74dde8bf21fb01fa2816385369c6ed70f2156b',"Movement speed in cold regions is 140%.")]
P('tip01_02_01', hdr('sha1:6006ff8c2f708f162e610d9a826b62c110b89eb0', "About Sortie Limits", None, 'soldier') + [
 lab('label', [8,54], 'sha1:9f6a27928c2843e6c792d94de598b5ac0ecba72c', "Terrain Limits"),
] + sum([[lab('k%d' % i, [l[0] + 1, l[1] + 1], kj, ke), cell('v%d' % i, r, vj, ve)] for i, (l, r, kj, ke, vj, ve) in enumerate(TERR)], []) + [
 dict(id='note', seed=[64,178], pad=[6,2,6,2], align='center',
  jp='sha1:dc34d38603ec34f123b4b9e95d1b011e46268768',
  en="Other units can sortie underwater too,\nbut they move at only 90% of normal speed."),
])

PIL_ = [([10,78,91,92],[91,78,361,92],'sha1:4e1ecd427cab05b440c37bbef566d5afada20d66',"No NT/Cyber-NT",'sha1:2726f0f3c81172c499a1a8f716e7fbd4a1082245',"Can't be flown by Newtypes or Cyber-Newtypes."),
        ([10,93,91,107],[91,93,361,107],'sha1:b05be16e503adf3dbba2e75707a9a2bf2c9adfc1',"NT/Cyber-NT Only",'sha1:eb63c98a83d0bf37cfe45f0e244a4c6c7fae80dd',"Only Newtypes and Cyber-Newtypes can fly these."),
        ([10,108,91,122],[91,108,361,122],'sha1:60ca3ac0d80b511bfb9d4902bc760213b71689d1',"CD/BM Only",'sha1:e1425a3b051a2883bd46e6f50d58c8f5f11e6918',"Only Coordinators and Boosted Men can fly these."),
        ([10,123,91,137],[91,123,361,137],'sha1:84284b4d7d041c77cddc393df6dce308c68e6d66',"Meister Only",'sha1:dc92f1df06718c3ded3fda74746d5a93caee1c33',"Only Gundam Meisters can fly these.")]
P('tip01_02_02', hdr('sha1:6006ff8c2f708f162e610d9a826b62c110b89eb0', "About Sortie Limits", None, 'soldier') + [
 lab('label', [8,62], 'sha1:56228fdf41ea5f9a8f8a1e49a9ed93f97825a69e', "Pilot Limits"),
] + sum([[lab('k%d' % i, [l[0] + 1, l[1] + 1], kj, ke), cell('v%d' % i, r, vj, ve)] for i, (l, r, kj, ke, vj, ve) in enumerate(PIL_)], []) + [
 dict(id='note', seed=[30,146], pad=[14,4,12,4],
  jp='sha1:bd7ca4d6f8fab4dc3fd489365176f8ce8ca49e82',
  en="Sortie limits are lifted once certain conditions are met, but size limits are never lifted. The effects on unit performance underwater, in deserts and so on also stay the same."),
])

P('tip01_03_00', hdr('sha1:ff7d1b8116770e532078dd42f07564e602c87b27', "About MS Transformation", None, 'soldier') + [
 dict(id='p1', erase=[16,57,355,118], mode='inpaint', box=[22,58,350,110], valign='top',
  jp='sha1:c423b06b603d0d8ca3681fbcc797a856113bddf8',
  en="Some MS can transform into a flight mode.\n\nTransforming gives you greater mobility than MS mode, so switching modes well lets you escape tight spots, ambush enemies and more."),
 dict(id='check', seed=[100,164], keep=[[0,150,371,171]], pad=[10,8,8,1],
  jp='sha1:173831258e29700e7b0b12bb4227c4cbb1ca6a36',
  en="Each MS has its own fixed main weapon when transformed. You can also ram enemies as a melee attack."),
])

P('tip01_04_00', hdr('sha1:ff7d1b8116770e532078dd42f07564e602c87b27', "MS Special Effects", None, 'soldier') + [
 dict(id='p1', seed=[44,56], pad=[6,2,6,2], align='center',
  jp='sha1:70e66559e26b0526e3a19cae557d40d18a6c61bc',
  en="Some units have special capabilities.\nLet's take a closer look at what they are."),
 lab('t1', [12,96], 'sha1:5f2160480a684ef6a4b7953c14c9b0c42efbe94e', "IF (I-field)", tip=9),
 dict(id='bg1', seed=[110,96], only_text=True, keep_tags=['t1']),
 dict(id='b1', mode='none', box=[16,0,354,126], after='t1', pol='light', ink=[245,245,245],
  jp='sha1:1e381ee33a56ee775eae4c88dc7c9af2f2218858',
  en="Beam shooting attacks have no effect on units equipped with an I-field. Physical shots are effective."),
 lab('t2', [12,130], 'sha1:c261a08ce9e6070d0dbe077d947d07a1e6bb2697', "PS (Phase Shift) Armor", tip=9),
 dict(id='bg2', seed=[20,128], only_text=True, keep_tags=['t2']),
 dict(id='b2', mode='none', box=[16,0,354,159], after='t2', ink=[245,245,245],
  jp='sha1:b5cc20f8814c82fe03f7f90cb945deeb0bb3b4bc',
  en="Physical shooting attacks have no effect on units with PS armor. Beam attacks are effective."),
 dict(id='p2', seed=[18,168], pad=[10,1,8,1],
  jp='sha1:7a793423218de8ad506493b3fabe465261745bc6',
  en="I-fields and PS armor have an energy gauge, which you can drain by hitting an I-field with beam shots or PS armor with physical shots. Once the gauge hits 0, attacks that had no effect until then will work."),
], pre_patch=[('tip01_04_01', 55, 9, 80, 35)],
   notes='sha1:91424dcaf99a33e78a761a450b5b38b8ba559402')

P('tip01_04_01', hdr('sha1:8d684025b0177fefdd2551f6fc52dee69c07fd4b', "MS Special Effects", None, 'soldier') + [
 dict(id='p1', seed=[28,58], pad=[6,2,6,2], align='center',
  jp='sha1:120b6d894a37fcc4ab23cf2f166c9be9dbd725e4',
  en="I-fields and PS armor recover if they go a while without being hit."),
 dict(id='p2', seed=[18,92], pad=[12,3,10,3],
  jp='sha1:1b42f649352aabe54ccd39a04e13cf798bd33a3f',
  en="The standard approach is to fight I-fields with physical shots and PS armor with beams. But if you have no choice except an attack type that gets deflected, be careful not to let up on your attack."),
 dict(id='g1', erase=[254,159,288,171], box=[255,158,290,172], style='label', pol='light', jp='sha1:eaf59e5c3bbebcab1dcfb2309b6ea59a62ce0c66', en="Gauge"),
 dict(id='g2', erase=[254,185,288,197], box=[255,184,290,198], style='label', pol='light', jp='sha1:eaf59e5c3bbebcab1dcfb2309b6ea59a62ce0c66', en="Gauge"),
])

P('tip01_04_02', hdr('sha1:8d684025b0177fefdd2551f6fc52dee69c07fd4b', "MS Special Effects", None, 'soldier') + [
 lab('t1', [12,62], 'sha1:6c29b9c071341e96ddfc12b63835b15d34589505', "Stealth", tip=9),
 dict(id='bg1', seed=[12,60], only_text=True, keep_tags=['t1']),
 dict(id='b1', mode='none', box=[16,0,354,103], after='t1', ink=[245,245,245],
  jp='sha1:ce69b1fd2bb60271cd4bb885a2accad4f3c3cdd6',
  en="Units with a stealth function enter stealth mode if they make no attacks other than melee for a set time. While stealthed, they don't show up on radar and are harder to lock on to."),
 lab('t2', [12,106], 'sha1:264cf22c606ce9a294b859dc05283d662288a226', "Freezyerd", tip=9),
 dict(id='bg2', seed=[118,106], only_text=True, keep_tags=['t2'], clear=[[150,107,300,119]]),
 dict(id='b2', mode='none', box=[16,0,354,121], after='t2', ink=[245,245,245],
  jp='sha1:ee646242eef6e18924f679356c99c5e995fcde64', en="Nullifies physical attacks."),
 dict(id='p1', seed=[26,128], pad=[12,3,10,3],
  jp='sha1:ec7e183e1c998f095eb6093f79c251b54292d72d',
  en="There are many other capabilities that give you an edge in battle.\n\nYou can also fit I-fields and PS armor with parts. The good ones do come at a price, though... Check how much G you have."),
])

SFS_T = "SFS (Sub-Flight Systems)"
SFS_J = 'sha1:b7ffe7319f06421e3429db0454ccdc4045c89ede'
P('tip01_05_00', hdr(SFS_J, SFS_T, None, 'ellen') + [
 dict(id='p1', seed=[26,54], pad=[6,1,6,1], align='center',
  jp='sha1:026b5d9d7f8d96e8dd301b86b577429d4cdcd086',
  en="I'm Ellen Rochefil, and I'll be explaining SFS!"),
 dict(id='p2', seed=[8,78], pad=[10,4,8,4],
  jp='sha1:6c9527e03023d5a3db7bfeaefbed510c7788d009',
  en="An SFS is a support craft that assists an MS with movement and attacks. There are two kinds: flight type and turret type. Flight-type SFS stand out for their high mobility and wide range of attacks. On top of your own unit's shooting attacks, you can use the SFS's own shooting and charge attacks, so you can strike from the air without losing any firepower. Turret-type SFS lack that mobility, but can fire powerful artillery shots instead.\n\nMobility or destructive power... it's a tough call!"),
])

P('tip01_05_01', hdr(SFS_J, SFS_T, None, 'ellen') + [
 dict(id='p1', seed=[44,58], pad=[6,1,6,1], align='center',
  jp='sha1:75a2c07e788cf7fc154d519b8d473f4c5f957aa1', en="Let's get right into how to use an SFS."),
 dict(id='sec', erase=[11,84,134,96], box=[12,83,200,97], style='head', pol='dark', ink=[70,70,70],
  jp='sha1:2dd8d46015203a4a6dd835cf4cd5a9e30da24004', en="Flight-Type SFS Controls"),
 lab('k1', [24,104], 'sha1:9180d41d0ae46738ec83bed6f16a31facab40b21', "Board"),
 cell('v1', [54,104,346,120], 'sha1:1ba4aa9120465ebcd9333b4986b3a1628b59f5fe',
      "Lock on and approach. Once aboard, you advance automatically.", pol='light', ink=[245,245,245]),
 lab('k2', [24,124], 'sha1:1580a79480b2a86fc081e3c7f032e79e0b6f2fe1', "Boost"),
 dict(id='v2', erase=[77,124,106,138], box=[78,123,182,139], ink=[245,245,245], **BTN, jp='sha1:ad905be0f23e45021df49238ec15d5454c396029', en="Button"),
 lab('k3', [188,124], 'sha1:36485c37a31ef371bf2e028365ff8c599090d406', "Down"),
 cell('v3', [217,123,347,139], 'sha1:4f97810a09519652123c60f0c47db693b7cb78bf', "D-pad Up", pol='light', ink=[245,245,245]),
 lab('k4', [24,142], 'sha1:3cf60ab3353e9ce0b1286e52087db5402a6f326e', "Turn"),
 cell('v4', [54,142,183,158], 'sha1:902d852450b57054becfa94f8a2e26711ec538d7', "D-pad Left/Right", pol='light', ink=[245,245,245]),
 lab('k5', [188,142], 'sha1:5681ddcd7d161835d24fcdc4578b6ba8925715b4', "Up"),
 cell('v5', [217,142,347,158], 'sha1:f034b4136d87be6f0d0e2fb351ecd05aea062165', "D-pad Down", pol='light', ink=[245,245,245]),
 lab('k6', [24,162], 'sha1:d5130de0a5d8e4227e555f3b3f21f1c14f651758', "Face Lock-On Target"),
 dict(id='v6', erase=[162,162,300,176], clear=[[240,161,270,177]], box=[165,161,345,177], ink=[245,245,245], pol='light',
  jp='sha1:d195040a3f21bf68724ee7a76e039b6f2b0b3fad', en="[[L]] Button while locked on"),
 lab('k7', [24,180], 'sha1:0fd570aa7afa1552a215376c03fff782c7ee52e9', "Leave SFS"),
 dict(id='v7', erase=[116,180,226,195], clear=[[118,179,136,196],[179,179,196,196]], box=[118,178,345,196], ink=[245,245,245], pol='light',
  jp='sha1:1b2b395afe7b06b56071422dd829ced71c3e10e3', en="[[x]] Button + [[sq]] Button"),
 TYPEA,
], imgs={'L': [242,162,26,13], 'x': [120,181,13,13], 'sq': [181,181,13,13]})

def btnrow(i, y, kj, ke):
    return [lab('k%d' % i, [24, y + 1], kj, ke),
            dict(id='b%d' % i, erase=[274, y + 2, 303, y + 15], box=[276, y, 346, y + 17], ink=[245,245,245], **BTN, jp='sha1:ad905be0f23e45021df49238ec15d5454c396029', en="Button")]
P('tip01_05_02', hdr(SFS_J, SFS_T, None, 'ellen') + [
 dict(id='sec', erase=[11,62,134,74], box=[12,61,200,75], style='head', pol='dark', ink=[70,70,70],
  jp='sha1:2f5059fbca8063763908f0f84ddf0c92debe3b7d', en="Flight-Type SFS Attacks"),
] + btnrow(1, 82, 'sha1:f4b4c185dd955b22ed48ef453b328cc66984f697', "Use MS Main Weapon") + btnrow(2, 101, 'sha1:640a8c58203f9c0f8d0a118a07cb429845ac2fbf', "SFS Charge Attack")
  + btnrow(3, 120, 'sha1:33ea206de8ed551546548bb915a8d532cacba853', "Use SFS-Mounted Weapon") + [
 dict(id='check', seed=[82,168], keep=[[0,150,371,172]], pad=[10,4,8,0],
  jp='sha1:6654740af3728322a2272bfaa3022c6cbef71f35',
  en="While on a flight-type SFS, you can switch main weapons as usual."),
 TYPEA,
])

P('tip01_05_03', hdr(SFS_J, SFS_T, None, 'ellen') + [
 dict(id='sec1', erase=[11,57,134,68], box=[12,56,200,69], style='head', pol='dark', ink=[70,70,70],
  jp='sha1:ac04469141dbb2979b2d205ee1bfdbb3fdc02f92', en="Turret-Type SFS Controls"),
 dict(id='p1', seed=[22,78], pad=[12,2,10,2], ink=[245,245,245],
  jp='sha1:159e2334d137f36f6ce58b07c6abfa2955932688',
  en="Boarding and leaving work the same as with a flight-type SFS. Movement is the same as for an MS, and you can dash and jump too."),
 dict(id='sec2', erase=[11,132,134,143], box=[12,131,200,144], style='head', pol='dark', ink=[70,70,70],
  jp='sha1:49217a7cdf51d7523c89d74e5dfa93ce94505dd5', en="Turret-Type SFS Attacks"),
] + btnrow(1, 152, 'sha1:dc038a4cedb25ce10d5e9198e6158ac818a67eba', "Use SFS-Mounted Weapon") + btnrow(2, 171, 'sha1:640a8c58203f9c0f8d0a118a07cb429845ac2fbf', "SFS Charge Attack") + [
 TYPEA,
])

P('tip01_06_01', hdr('sha1:8d684025b0177fefdd2551f6fc52dee69c07fd4b', "MS Special Effects", None, 'soldier') + [
 dict(id='p1', seed=[28,58], pad=[6,2,6,2], align='center',
  jp='sha1:120b6d894a37fcc4ab23cf2f166c9be9dbd725e4',
  en="I-fields and PS armor recover if they go a while without being hit."),
 dict(id='p2', seed=[18,92], pad=[12,3,10,3],
  jp='sha1:0f166a712b5660bf9875d624dd46a37d508dd384',
  en="The standard approach is to fight I-fields with physical shots and PS armor with beams. But if you have no choice except an attack type that gets deflected, I recommend attacking without a pause."),
 dict(id='g1', erase=[254,159,288,171], box=[255,158,290,172], style='label', pol='light', jp='sha1:eaf59e5c3bbebcab1dcfb2309b6ea59a62ce0c66', en="Gauge"),
 dict(id='g2', erase=[254,185,288,197], box=[255,184,290,198], style='label', pol='light', jp='sha1:eaf59e5c3bbebcab1dcfb2309b6ea59a62ce0c66', en="Gauge"),
], notes="Variant of tip01_04_01 (last sentence and gauge order differ); possibly unused.")
