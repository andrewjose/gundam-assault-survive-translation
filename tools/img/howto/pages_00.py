# HOW TO pages tip00_*: PILOTS (+ tip00_05/06 Special skills, Let's CAPTURE!)
from common import hdr
PAGES = []
def P(page, regions, **kw):
    d = dict(page=page, regions=regions); d.update(kw); PAGES.append(d)

P('tip00_00_00', hdr('sha1:44f893c41221d5528ba4a918b9d43f7e0a858c54', "About Pilots", 'pilot', 'noel') + [
 dict(id='p1', seed=[342,72], align='center',
  jp='sha1:711b7344059e60f6b66ce1b4714aea8261b1adee',
  en="First off, I'm Noel Anderson, and I'll be explaining how pilots are created and what types there are. Nice to meet you!"),
 dict(id='p2', seed=[330,118],
  jp='sha1:4e1a57968de0660382a928dca3698ecd9b777934',
  en="On the battlefield, the basic unit is a three-pilot squad, so your main pilot, your alter ego, always fights alongside two partners."),
 dict(id='check', seed=[300,174], pad=[10,4,8,2],
  jp='sha1:0a0709b147e52204e550759e8f452c2cf1526a51',
  en="Pilots gain experience and grow stronger with every sortie. That's why it's important to choose carefully from the start and gather squad members you can stay with for the long haul."),
 dict(id='p3', seed=[60,198], align='center',
  jp='sha1:8ccfe22fa0fd93502dc0fa972d54fce0c5ac83dd',
  en="I hope you meet some good partners."),
])

P('tip00_01_00', hdr('sha1:fbb38fcda86602ef4f9370c420529901f49a63f0', "Creating a Pilot", 'pilot', 'noel') + [
 dict(id='p1', seed=[340,100], pad=[10,4,8,4],
  jp='sha1:b49a66028becf500fe87aa2a13b535b19ce2f3f7',
  en="Now, let me explain how to create pilots. You've most likely created your main pilot before coming here, so I'll just briefly go over creating other pilots.\n\nTo create a new pilot, select [[edit]]. In [[edit]], you can create new characters or overwrite existing ones."),
 dict(id='check', seed=[300,203], pad=[10,4,8,2],
  jp='sha1:7a32194acfef910ebbf1b50c4a3227d8c0899807',
  en="At the start, two test pilots are assigned in addition to your main pilot. If you'd rather choose your own partners, create new pilots."),
], imgs={'edit': ['c', 238,124]})

P('tip00_01_01', hdr('sha1:fbb38fcda86602ef4f9370c420529901f49a63f0', "Creating a Pilot", 'pilot', 'noel') + [
 dict(id='p1', seed=[18,62], pad=[8,3,8,3],
  jp='sha1:7daae51cf2447768a0d35c5015c954433280d6e5',
  en="There are two ways to create a pilot. One is to customize everything from name to aptitudes, just as you did with your main pilot."),
 dict(id='p2', seed=[30,108], pad=[12,4,10,4],
  jp='sha1:eaf72516709173d57bc857515903e3788cbadaca',
  en="The other is automatic generation. It's a handy feature that creates a pilot for you, but which pilot you get is completely random, and you can't choose their stats or skills either."),
])

P('tip00_02_00', hdr('sha1:784c65949ab4428d5e52bee6a541e8b641c580f3', "Custom and Guest Pilots", 'pilot', 'noel') + [
 dict(id='p1', seed=[330,85], align='center',
  jp='sha1:951775135fb5831fce404ae86f2100f72c708321',
  en="There are two kinds of pilots you can use:\ncustom pilots and guest pilots."),
 dict(id='custom', seed=[340,118], pad=[5,2,5,2],
  jp='sha1:c1dd744861b82a158679915d374f65e16c532ab2',
  en="Custom pilots are the pilots you create yourself. Their starting stats are low, but the more often they go into battle, the more their rank, stats and skills grow."),
 dict(id='guest', seed=[340,160], pad=[5,2,5,2],
  jp='sha1:dbab6ef175c620d42f3b5ff520dd8e0f01ebfa09',
  en="Guest pilots are pilots who become available as you progress through the game. Some guest pilots have extremely high stats right from the start, but unlike custom pilots, they come with various restrictions on their use."),
])

P('tip00_02_01', hdr('sha1:784c65949ab4428d5e52bee6a541e8b641c580f3', "Custom and Guest Pilots", 'pilot', 'noel') + [
 dict(id='p1', seed=[322,70], align='center',
  jp='sha1:c3abcf2e129e880e9aef83674fe6a1b13122e3c2',
  en="Guest pilots have restrictions like these:"),
 dict(id='r1', seed=[330,110], pad=[30,1,12,1], keep=[[0,0,50,220]],
  jp='sha1:439199b5700f8b066b18c6b977c1c7a0e1aab1f6', en="Their rank does not go up."),
 dict(id='r2', seed=[330,134], pad=[30,1,12,1], keep=[[0,0,50,220]],
  jp='sha1:6281234668bff9ec5fad04e910bb4f7fd15af8c9', en="Their skills cannot be changed."),
 dict(id='r3', seed=[330,158], pad=[30,1,12,1], keep=[[0,0,50,220]],
  jp='sha1:8c00f2348a8c3cf72fb4e86f510cdc5c7ffdab13',
  en="Only usable in their own faction until conditions are met."),
 dict(id='r4', seed=[330,182], pad=[30,1,12,1], keep=[[0,0,50,220]],
  jp='sha1:25ed69a71b71474506dd3830633505af74ef39ba',
  en="Their stats don't go up until certain conditions are met."),
])

P('tip00_02_02', hdr('sha1:784c65949ab4428d5e52bee6a541e8b641c580f3', "Custom and Guest Pilots", 'pilot', 'noel') + [
 dict(id='p1', seed=[345,120], pad=[12,4,10,4],
  jp='sha1:d6e1574b9dfb038cd4cd05bd45481c22ae73c1ff',
  en="Guest pilots also come with a variety of skills from the start, but these can't be shared with custom pilots. Skills for custom pilots have to be bought separately at the Shop.\n\nThat's all on custom pilots and guest pilots."),
 dict(id='p2', seed=[40,175], align='center',
  jp='sha1:887f05007ad2edf25c7f6b3bb51866a6e36e47a9',
  en="So what exactly are skills?\nSecond Lieutenant Hebner will explain them in detail."),
])

P('tip00_03_00', hdr('sha1:40d7e4eaebfb2ac1092a7bedeb04850a388d0f74', "About Pilot Skills", 'pilot', 'charlotte') + [
 dict(id='p1', seed=[340,75], align='center',
  jp='sha1:65c0259551813dd34a0d3140b2666d29a8aa1072',
  en="I'm Charlotte Hebner, and I'll be explaining skills. Skills are\nan important element that broadens your options in combat."),
 dict(id='p2', seed=[340,110], pad=[10,3,8,3],
  jp='sha1:d5569bbabdfd6a1f505eca485a4a52dbc8bbf5d3',
  en="There are two kinds of skills: [[auto]] and [[special]].\n\n[[auto]] skills have effects that are always active. [[special]] skills, on the other hand, activate when your unit's durability runs low; some take effect for an instant, while others last for a set time."),
 dict(id='check', seed=[330,203], pad=[12,4,8,2],
  jp='sha1:a71b7a86f86fe4fdf8a5ddcd938598a1bb338dd0',
  en="Each pilot can have two [[auto]] skills and one [[special]] skill."),
], imgs={'auto': ['c',100,104], 'special': ['c',160,104]})

P('tip00_03_01', hdr('sha1:40d7e4eaebfb2ac1092a7bedeb04850a388d0f74', "About Pilot Skills", 'pilot', 'charlotte') + [
 dict(id='p1', seed=[30,80], diff=12, pad=[10,3,8,3],
  jp='sha1:1d4a724fd5bf7ea885b9b81f7432c0223eee952c',
  en="Skills have levels, and each one maxes out at Lv5. Skill levels rise as you keep using them, so if you have a favorite skill, make a point of equipping it when you sortie."),
 dict(id='check', seed=[30,152], diff=12, pad=[10,4,8,2],
  jp='sha1:f3e80ce5cba4a502faa21fccaa523edc96a0e544',
  en="Skill levels are also tracked per pilot. If one pilot raises a skill to Lv5 and another pilot equips it, the level doesn't carry over."),
 dict(id='p3', seed=[45,185], diff=12, align='center',
  jp='sha1:c35e870f6e9e5ce4d77d97f87ef4da5d5c09c3ae',
  en="Try to choose skills efficiently, matching them to your pilot's stats and the performance of the unit they fly."),
])

P('tip00_04_00', hdr('sha1:1523cf0858dedb3a92c2b8d5f42c220729cf10a8', "About [[tauto]] Skills", 'pilot', 'charlotte', title_clear=[[84,17,131,38]]) + [
 dict(id='p1', seed=[352,70], pad=[6,1,6,1], align='center',
  jp='sha1:692aa0c3b9dff5e18f90f567794f4278a7d690dd',
  en="[[auto]] skills come in two kinds: innate skills and optional skills."),
 dict(id='p2', seed=[352,128], pad=[8,3,6,3],
  jp='sha1:af4f2b5e3131b2d92e5b94d8476322ef5de7642b',
  en="Innate skills are abilities only certain pilots have, coming from talent they were born with or from power gained through special treatment. An innate skill takes up one skill slot and can't be removed, but it's a high-spec skill that more than makes up for it."),
 dict(id='p3', seed=[352,152], pad=[12,3,6,3],
  jp='sha1:fab16331d686b7b16218db29be9bc5085fa64823',
  en="Optional skills, on the other hand, can be learned by anyone. Pilots without an innate skill can have two optional skills."),
 dict(id='p4', erase=[34,186,298,208], box=[34,186,298,208], align='center',
  jp='sha1:7e04e3154c264ef9483f0fd8885a26465e14d60e',
  en="Now, let's take a look at some actual skills."),
], imgs={'tauto': ['c',105,28], 'auto': ['c',50,70]})

# tag rows: tag text erased (light) + body text with a first-line indent after the tag
P('tip00_04_01', hdr('sha1:1523cf0858dedb3a92c2b8d5f42c220729cf10a8', "About [[tauto]] Skills", 'pilot', 'charlotte', title_clear=[[84,17,131,38]]) + [
 dict(id='label', tag=[146,50], tip=0, jp='sha1:c4a2344d83500332473010329a651f019cc452f0', en="Innate Skills"),
 dict(id='t1', tag=[12,66], jp='sha1:12536dede790e9eeca8f9055966b281642ea72a9', en="NT (Newtype)"),
 dict(id='t2', tag=[12,96], tag_w=84, jp='sha1:48254974d7d11716b0473d31c971bac477926eef', en="Cyber-Newtype"),
 dict(id='t3', tag=[12,141], jp='sha1:409fa7d0a25e8494e632d22271ff28668592df1d', en="CD (Coordinator)"),
 dict(id='t4', tag=[12,171], jp='sha1:4ef59cf7bb7cba5acaad95def6cacf55d1b700fb', en="BM (Boosted Man)"),
 dict(id='bg', seed=[8,58], only_text=True, keep_tags=['label','t1','t2','t3','t4']),
 dict(id='b1', mode='none', box=[22,0,360,95], after='t1',
  jp='sha1:5e5cb559a8bf63519739e33d660e501921d445da',
  en="Pilots with greater piloting skill than normal. They can fly NT/Cyber-Newtype-only units, which are considered hard to handle."),
 dict(id='b2', mode='none', box=[22,0,360,142], after='t2',
  jp='sha1:d52aeac6a048f391e215da2890a924d302a345d2',
  en="Artificially created NTs. They have high piloting skill and can fly NT/Cyber-Newtype-only units, but drugs and psychological conditioning make their power highly unstable."),
 dict(id='b3', mode='none', box=[22,0,360,172], after='t3',
  jp='sha1:92d5637a1610d73ade5347e773e8522c28be7d12',
  en="Pilots with heightened abilities from genetic manipulation before birth. They can fly CD/BM-only units."),
 dict(id='b4', mode='none', box=[22,0,360,215], after='t4',
  jp='sha1:63a2462da666be722453aaae911a6c14c5f220e6',
  en="Like Cyber-Newtypes, Boosted Men gained high abilities through human experimentation. They can fly CD/BM-only units, but their power is also unstable due to the side effects of drugs."),
], imgs={'tauto': ['c',105,28]})

P('tip00_04_02', hdr('sha1:1523cf0858dedb3a92c2b8d5f42c220729cf10a8', "About [[tauto]] Skills", 'pilot', 'charlotte', title_clear=[[84,17,131,38]]) + [
 dict(id='label', tag=[146,50], tip=0, jp='sha1:c4a2344d83500332473010329a651f019cc452f0', en="Innate Skills"),
 dict(id='t1', tag=[12,66], jp='sha1:241338c29e9d0bb2f7739f694a191710406372a3', en="Gundam Meister"),
 dict(id='t2', tag=[12,96], tag_w=72, jp='sha1:4113587f5373a2fb59cd8fa08a2e947afd77acc7', en="Divine Skill"),
 dict(id='bg', seed=[8,58], only_text=True, keep_tags=['label','t1','t2']),
 dict(id='b1', mode='none', box=[22,0,360,96], after='t1',
  jp='sha1:c5c54df0f33053d786f585746bfe3d54391e4fb3',
  en="Pilots qualified to fly the Gundams equipped with original GN Drives."),
 dict(id='b2', mode='none', box=[22,0,360,131], after='t2',
  jp='sha1:664c0638a12301abb5cc5a447f51f402a400cea7',
  en="Pilots with this skill transcend the NT, CD/BM, Meister and other categories, and can fly any unit."),
 dict(id='p3', seed=[12,136], pad=[10,4,8,4],
  jp='sha1:92a2f5b025abd5deac036ea06271aa44266c0bfb',
  en="Pilots who fit none of the above are called Oldtypes, Naturals and so on. They have high starting stats, but grow more slowly in exchange. They can also fly EXAM-equipped units, which NTs and Cyber-Newtypes can't."),
], imgs={'tauto': ['c',105,28]})

P('tip00_04_03', hdr('sha1:1523cf0858dedb3a92c2b8d5f42c220729cf10a8', "About [[tauto]] Skills", 'pilot', 'charlotte', title_clear=[[84,17,131,38]]) + [
 dict(id='label', tag=[146,62], tip=0, diff=14, jp='sha1:ffa162b5dccf0a6529aedf072f6f048ca310c592', en="Optional Skills"),
 dict(id='p1', seed=[6,72], keep_tags=['label'], clear=[[134,79,182,96]], pad=[6,4,6,4],
  jp='sha1:b04dabe0b8ad25053e97e07bf181e96f24ebd2ba',
  en="There are 23 [[auto]] skills in all that you can equip and swap freely.\n\nTheir effects vary: some reduce SP gauge consumption, others raise the damage you deal to certain enemies, and so on."),
 dict(id='p2', seed=[14,154], pad=[10,4,8,4],
  jp='sha1:524325fde92bb4a372efe2a3b7db06f3617c0f47',
  en="Try out lots of combinations, and be sure to find the set of skills that suits your fighting style."),
], imgs={'tauto': ['c',105,28], 'auto': ['c',150,87]})

P('tip00_05_00', hdr('sha1:21cd20a450a1b9444918bf5ff3aeaa83e4828f4a', "About [[tspecial]] Skills", 'pilot', 'charlotte', title_clear=[[84,17,139,38]]) + [
 dict(id='p1', seed=[345,100], pad=[10,4,8,4],
  jp='sha1:9e9f572b2e3d6043bf3a84548bedb00576cd05dc',
  en="Special skills activate automatically when your unit's HP drops. There are five activation thresholds for remaining HP: 99%, 50%, 30%, 20% and 10%.\n\nSpecial skills that activate at lower HP certainly promise stronger effects. But if the enemy shoots you down before the skill can trigger, it's all for nothing. Weigh your own piloting skill against what each skill does, and put your skills to effective use."),
 dict(id='check', seed=[350,200], pad=[8,2,8,1],
  jp='sha1:0eed24752ef660e97357dbb37dc938dca5f2ea67',
  en="Also, a [[special]] skill can activate only once per sortie."),
], imgs={'tspecial': ['c',110,28], 'special': ['c',80,200]})

P('tip00_06_00', hdr("Let's CAPTURE!", None, 'situation', 'hoa') + [
 dict(id='p1', seed=[345,140], pad=[8,4,8,4],
  jp='sha1:121d4855a5d52b8a74ca807c30940eab852042d6',
  en="When you lock on to an enemy, have you ever seen [[cap]] displayed under its HP bar? Units showing this mark can be captured... in other words, you can take them for yourself.\n\nCapturing is very simple. When you find a unit marked [[cap]], just shoot it down as usual."),
 dict(id='check', seed=[340,200], pad=[12,4,8,2],
  jp='sha1:05ff3e07b4604126d19d5b57fdd62f187cb58a25',
  en="However, the capture doesn't count unless the mission succeeds. That's the one thing to watch out for."),
], imgs={'cap': ['c',255,72]})

P('tip00_06_01', hdr("Let's CAPTURE!", None, 'situation', 'hoa') + [
 dict(id='p1', seed=[340,66], pad=[6,3,6,3],
  jp='sha1:600e6cfa697b646e42f0b0d6feb9918f07fd0aab',
  en="Frankly, whether [[cap]] appears is down to luck. The more powerful the unit, the lower the chance it will be marked [[cap]]."),
 dict(id='p2', seed=[345,190], pad=[12,4,10,4],
  jp='sha1:547af33d7a838a52d04db3ac3861b2a0dc811d4a',
  en="Captured units also go on sale in the Shop after the mission. I'm sorry we can't just hand them over for free, but for the pilots' safety, we can't supply them until they've been properly serviced. You'll have to pay for the refit, but please don't be mad at us!"),
], imgs={'cap': ['c',50,72]})
