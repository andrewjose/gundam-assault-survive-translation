# HOW TO pages tip02_*: SORTIE PREP (Ann Freeberg; pages 06-07 Noel Anderson)
from common import hdr
from tables import table, lab
PAGES = []
def P(page, regions, **kw):
    d = dict(page=page, regions=regions); d.update(kw); PAGES.append(d)
T3J = 'sha1:19dd96868f8a559c34dbcd701869de806dcd20c1'; T3E = "Unit, SFS & Weapon Tuning"

P('tip02_00_00', hdr('sha1:c3d8b5d0b517d2b5117c5818f5beead1e61e084c', "About Sortie Preparation", 'prep', 'ann') + [
 dict(id='p1', erase=[24,60,350,93], mode='phase', period=1, pol='dark', thr=10, grow=1, lines_ok=False, box=[26,60,350,94], align='center',
  jp='sha1:1704a82ee9edb8cee824a3104f736e506b64ca12',
  en="I'll explain how to prepare before a sortie, from organizing squads to servicing units. I'm Ann Freeberg, and I'll be your guide. Nice to meet you!"),
 dict(id='p2', erase=[24,130,350,184], mode='phase', period=1, pol='dark', thr=10, grow=1, lines_ok=False, box=[26,128,346,184],
  jp='sha1:2d836a4c47e022f436571df71d0e474e70bf7197',
  en="To prepare for a sortie, you, as squad leader, will organize your squad. Besides assigning personnel and units, you can also tune each unit here."),
], notes='sha1:e8ca0916ed6c653ff133aef88b144a814a994c59')

P('tip02_01_00', hdr('sha1:abdd14f7587c09ee028f96851aacaca3aa03d444', 'About "G"', 'prep', 'ann') + [
 dict(id='p1', erase=[16,68,354,86], mode='phase', period=1, pol='dark', thr=10, grow=1, lines_ok=False, box=[18,67,354,87], align='center',
  jp='sha1:823609abbe86f315a3cf1513a8df897361f645b2',
  en='Now let me explain "G", the points you need for tuning.'),
 dict(id='p2', erase=[16,100,354,177], mode='phase', period=1, pol='dark', thr=10, grow=1, lines_ok=False, box=[20,99,352,178],
  jp='sha1:de4fb35d65c20506636e8969867b02ee65a852e6',
  en='"G" are the points you earn when a mission succeeds. You spend the G you save up on MS tuning and on shopping at the Shop.\n\nYou need G for just about everything, so don\'t waste it!'),
])

P('tip02_02_00', hdr(T3J, T3E, 'prep', 'ann') + [
 dict(id='p1', seed=[8,54], pad=[8,2,8,2],
  jp='sha1:fefe68ba3865fe72c053d07fdfc5be6b19abdb50',
  en="Press the [[tri]] button on the unit select screen to open that unit's tuning screen. Here you can upgrade the performance of units and weapons."),
 dict(id='p2', seed=[8,98], pad=[14,4,10,4], ink2=[232,96,48],
  jp='sha1:855482400d440c45c90ccbd1125f628e0006031a',
  en="To upgrade, you spend G to get TP (Tune Points) and assign them to each stat. {k}Each TP costs 100G.{/} You can reassign TP as many times as you like, but be careful: once G has been turned into TP, it can't be turned back."),
 dict(id='p3', erase=[20,184,296,203], box=[20,182,294,205], align='right', pol='light',
  jp='sha1:31e98854e86a4c3743b0cc1631a22fa24c503def', en="You can assign TP to the following stats."),
], imgs={'tri': ['c',112,64]})

UNIT = [(68,81,"HP","HP",'sha1:fa4ec3500fc8ac6c5339f7c2e13f47d24c3694b4',"Drops when hit; the unit is destroyed at 0."),
        (82,95,'sha1:b1e06c09051762f49525404aee4793c0e8c4acea',"Physical Defense",'sha1:c6e4cea10efb98169f3be890056e715ce424b15f',"Defense against physical weapons."),
        (96,109,'sha1:230d5c8a4c304154fa41512be959e402c6155ccc',"Beam Defense",'sha1:1b8713429ec04e3452bf16db2ab15186bbdd8596',"Defense against beam weapons."),
        (110,123,'sha1:1a77551fd2f9305f59c43f409726e619e8ba5476',"Mobility",'sha1:2eccdef1ffb1c2cea434ad9538533ac750e6dfdd',"Movement speed. Higher is faster."),
        (124,137,'sha1:2cb7e8d07782ddd0ef276634e76d3ee128d3bc80',"Thruster Output",'sha1:fe55c851a34a14a57e68aec0b9af70c9e2c7d6d0',"Higher values reduce thruster gauge consumption."),
        (138,151,'sha1:cb26f0286d860311a27769ea9cdaa6c20296b9cf',"Thruster Speed",'sha1:c6b037d624dbfbba0fd4e49b432a062e11b41ae6',"Higher values mean faster movement while using thrusters."),
        (152,165,'sha1:b8c43ee434f2cbfb3661c32a12ad87e71960f0d7',"Radar",'sha1:e73396e20d461ce090df6c6cb47f482b2ff87172',"Higher values widen the radar's effective range."),
        (166,192,'sha1:54dc8264bb8cd63ff0b5cee40139dc49a38e03c0',"Balancer",'sha1:afaa7974c3baac05acffb82d62f79e32e4fe5e77',"Higher values shorten the time it takes to recover\nyour stance after landing from a jump."),
        (193,206,'sha1:c951f6c406069689cb9bc07627aba88f047f500d',"Turn Speed",'sha1:c0a9ba649cc8a42205787050dd32493612dac264',"Higher values make the unit turn faster.")]
P('tip02_02_01', hdr(T3J, T3E, 'prep', 'ann') + [lab('label', [8,54], 'sha1:3c3ee42010a879529dff90ec141b423ba503d023', "Unit")] + table(UNIT))

WPN = [(71,85,'sha1:49595862cd1fdeab046835b04443c8da64a56135',"Power",'sha1:51ba84d75997d1933c4c57887c0970189ebf9a3b',"Higher values deal more damage."),
       (86,100,'sha1:9e59638e99aaa1cb94868856136fec7be81c96c2',"Accuracy",'sha1:974c3343dd5cedb422338e4384caf39cb11973a3',"Higher values improve accuracy."),
       (101,115,'sha1:fbe90e46cf436a38d3d2551cebdfa6f77a43593d',"Rapid Fire",'sha1:05fc54e6cb4a9d403d51e51e89103b96ab5fd076',"Increases the number of consecutive shots."),
       (116,130,'sha1:75ec484d09fce897090892cafcddd9ed8380fc6c',"Velocity",'sha1:c9f5afe6359f4d084e68523d3a8b98809bf520b2',"Projectile speed. Higher is faster."),
       (131,145,'sha1:00db275c6102d393b9b690efb4e4b9238ec72ceb',"Reload",'sha1:b1e2c7ed0b5ba95c2162755549c942c79af15ba9',"Time to reload after running out of ammo."),
       (146,160,'sha1:a09fe24a9061617db551811fb704bb6f3bc2f94e',"Ammo",'sha1:9ab10c26181da241c70cca345e4646c095f1fcb9',"Magazine size. Higher means more rounds."),
       (161,175,'sha1:5aa062706682c0a76384a23611f17709309878f4',"Shield Durability",'sha1:3ad734b85b46431f70ac4b9accc34113c801c7c5',"Drops when hit; the shield is destroyed at 0.")]
P('tip02_02_02', hdr(T3J, T3E, 'prep', 'ann') + [lab('label', [8,55], 'sha1:d6a275b81e78a032adf82797ebf6e503c39f2ea8', "Weapons")] + table(WPN))

SFS = [(71,85,"HP","HP",'sha1:fa4ec3500fc8ac6c5339f7c2e13f47d24c3694b4',"Drops when hit; the SFS is destroyed at 0."),
       (86,100,'sha1:b1e06c09051762f49525404aee4793c0e8c4acea',"Physical Defense",'sha1:c6e4cea10efb98169f3be890056e715ce424b15f',"Defense against physical weapons."),
       (101,115,'sha1:230d5c8a4c304154fa41512be959e402c6155ccc',"Beam Defense",'sha1:1b8713429ec04e3452bf16db2ab15186bbdd8596',"Defense against beam weapons."),
       (116,130,'sha1:1a77551fd2f9305f59c43f409726e619e8ba5476',"Mobility",'sha1:1e57ed187aa2f3911017a0124105c4a07e0d62cc',"Movement speed without thrusters. Higher is faster."),
       (131,145,'sha1:2cb7e8d07782ddd0ef276634e76d3ee128d3bc80',"Thruster Output",'sha1:fe55c851a34a14a57e68aec0b9af70c9e2c7d6d0',"Higher values reduce thruster gauge consumption."),
       (146,160,'sha1:cb26f0286d860311a27769ea9cdaa6c20296b9cf',"Thruster Speed",'sha1:c6b037d624dbfbba0fd4e49b432a062e11b41ae6',"Higher values mean faster movement while using thrusters."),
       (161,175,'sha1:c951f6c406069689cb9bc07627aba88f047f500d',"Turn Speed",'sha1:7f7fa6cff4df5f471fdec6f22ba7a68430de2ee3',"Higher values mean faster turning."),
       (176,190,'sha1:1e1ce074bf17e85a3f38bbcd67502475135ee304',"Charge Power",'sha1:ca1f76afb40a99b6c0b323d127c564e9f7d718d1',"Damage dealt to enemies by charge attacks."),
       (191,205,'sha1:49595862cd1fdeab046835b04443c8da64a56135',"Power",'sha1:1f1308f51cc50032ebf3aede5c2de32d77fc6ee9',"Weapon attack power. Higher values deal more damage.")]
P('tip02_02_03', hdr(T3J, T3E, 'prep', 'ann') + [lab('label', [8,55], "SFS", "SFS")] + table(SFS))

SFS2 = [(71,85,'sha1:9e59638e99aaa1cb94868856136fec7be81c96c2',"Accuracy",'sha1:7f2221f0b50bf540aec33b59d0284d91404b7985',"Weapon accuracy. Higher values improve accuracy."),
        (86,100,'sha1:75ec484d09fce897090892cafcddd9ed8380fc6c',"Velocity",'sha1:c9f5afe6359f4d084e68523d3a8b98809bf520b2',"Projectile speed. Higher is faster."),
        (101,115,'sha1:00db275c6102d393b9b690efb4e4b9238ec72ceb',"Reload",'sha1:b1e2c7ed0b5ba95c2162755549c942c79af15ba9',"Time to reload after running out of ammo."),
        (116,130,'sha1:a09fe24a9061617db551811fb704bb6f3bc2f94e',"Ammo",'sha1:9ab10c26181da241c70cca345e4646c095f1fcb9',"Magazine size. Higher means more rounds.")]
P('tip02_02_04', hdr(T3J, T3E, 'prep', 'ann') + [lab('label', [8,55], "SFS", "SFS")] + table(SFS2) + [
 dict(id='note', seed=[8,136], pad=[8,3,8,3],
  jp='sha1:b386caba439174363ca17b71936b2bb9da07d723',
  en="Until you're used to the battlefield, it may be wise to raise HP and defense so your unit won't go down right away when it takes hits.\n\nThere's also a limit to how much TP each unit can take. Build a well-rounded unit, or specialize in one area...? That's up to your judgment as squad leader. Good luck!"),
])

P('tip02_03_00', hdr('sha1:97fbfe6d612f123f41156ce1f10208f238e9e9a4', "About Overspec", 'prep', 'ann') + [
 dict(id='p1', seed=[8,54], pad=[10,4,8,4],
  jp='sha1:4b528f4444cf108a91d7fce162973d801e3b7c02',
  en="Apart from each unit's TP limit, every stat also has its own performance cap. But by spending three times the usual G, you can tune past that cap.\n\nThis is called Overspec. The overspec portion of the tuning bar is shown in red."),
 dict(id='check', seed=[84,150], keep=[[0,140,371,157]], pad=[10,6,8,0],
  jp='sha1:afc659e2f176e5d11521edeec8920cad21493dc6',
  en="I hear certain conditions also let you detune units. You could deliberately lower a base stat, turn it into TP and power up other stats even more... Someday you'll be able to customize units exactly as you like."),
])

P('tip02_04_00', hdr('sha1:52c270402a9d61c562538def037127c4adc9ea78', "Upgrading with Parts", 'prep', 'ann') + [
 dict(id='p1', seed=[8,56], pad=[8,3,8,3],
  jp='sha1:67e8f2696760a194f7afea24b070f2543956c467',
  en="Fitting parts to a unit adds new functions. There's a wide range of parts, from simple stat boosters to ones with special effects."),
 dict(id='check', seed=[22,116], keep=[[0,104,371,121]], pad=[22,7,8,2],
  jp='sha1:d1eebd59a2affb5fa7ac68d1d2223afd2edc6bc8',
  en="However, each unit can be fitted with only one part. A part also can't be fitted if it's larger than the unit's size."),
 dict(id='p2', seed=[8,168], pad=[8,3,8,3],
  jp='sha1:d018477f6b07a2906a93744501ad815779f72d81',
  en="Rumor has it there's even a funny part whose performance goes up or down with every sortie. It's not practical, but... aren't you a little curious?"),
])

P('tip02_05_00', hdr('sha1:cff0f35cc08fee54603a7b5c6c5a15e768e62fd4', "About Pilot Customization", 'prep', 'noel') + [
 dict(id='p1', seed=[20,56], pad=[8,3,8,3], align='center',
  jp='sha1:f8c64677f3fefc5476b9a75723039efb381c7768',
  en="Since I covered pilots, I'll be explaining pilot customization too."),
 dict(id='p2', seed=[12,96], pad=[12,4,10,4],
  jp='sha1:4d5bfcd88b4053d9b389240eed8e060a4080acbc',
  en="Press the [[tri]] button on the custom pilot select screen to open that pilot's customization screen. Here you can change their skills and title."),
 dict(id='g1', seed=[24,162], keep=[[46,178,142,202]], mode='none', box=[30,164,344,178], align='center', pol='light',
  jp='sha1:b9e2033bcf2f80b061b0d5c6b3cf842d38ccb372', en="Skills are explained in detail in the Pilots section,"),
 dict(id='g2', mode='none', box=[148,180,344,201], align='left', ink=[245,245,245],
  jp='sha1:70b1eaef00f697c6c555d87c1c5a833cdd0af74f', en="so be sure to take a look."),
 dict(id='btn', erase=[52,184,136,197], box=[52,183,136,198], style='head', align='center', pol='dark',
  jp='sha1:b37df19ef8ff2e38ba9fca455cd5bdca75947f0c', en="Pilots"),
], imgs={'tri': ['c',186,108]})

P('tip02_05_01', hdr('sha1:cff0f35cc08fee54603a7b5c6c5a15e768e62fd4', "About Pilot Customization", 'prep', 'noel') + [
 dict(id='p1', seed=[18,62], pad=[14,4,12,4],
  jp='sha1:c3c2fa542a2c815a8a808f4818dd3decfdfbc575',
  en="On the pilot customization screen, you can also give your pilot a title. Titles are made by freely combining three words. The title you create appears on the results screen in versus battles."),
 dict(id='check', seed=[42,148], keep=[[0,138,371,153]], pad=[10,6,8,2],
  jp='sha1:fadf50e544e59e4918fce34a61ccb2102ba9d6a3',
  en="You can buy words for titles at the Shop! Create a favorite title that's all your own."),
])

P('tip02_06_00', hdr('sha1:c223883a513fa4aba382b90b18c06236d5434f4b', "About Custom Squads", 'prep', 'noel') + [
 dict(id='p1', seed=[14,54], pad=[10,4,8,4],
  jp='sha1:7be8d8851b317984bf66e5b34201d73d1d85987c',
  en="When you sortie, you form a squad by choosing pilots and units, but reorganizing it into a ground squad, a space squad and so on to suit each situation gets tedious.\n\nThat's where the Custom Squad feature comes in handy."),
 dict(id='check', seed=[100,124], keep=[[0,114,371,129]], pad=[10,6,8,2],
  jp='sha1:71a2b4eab998f61d5aec79c7b3be7402acf7007d',
  en='Select "Save" under Custom Squad at the top right of the formation screen to store your current squad.'),
 dict(id='p2', seed=[12,164], pad=[10,3,8,3],
  jp='sha1:3ee3b03d329e03559603c011a21096614dbd876a',
  en="You can save up to 45 squads, so it's handy to build variations for each battlefield, such as space or underwater combat, and store them under easy-to-recognize names."),
])
