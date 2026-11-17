# HOW TO pages tip04_* NETWORK, tip05_* SHOP, tip06_* OPTIONS
from common import hdr
from tables import cell, lab, keyrow
PAGES = []
def P(page, regions, **kw):
    d = dict(page=page, regions=regions); d.update(kw); PAGES.append(d)
WM = dict(pol='dark', thr=30)     # pages with faint background watermarks: only remove strong dark text

P('tip04_00_00', hdr('sha1:da2d9204ae389aae4e47e7ca0aebcf5eeeffaa7c', "About Network Play", 'net', 'charlotte') + [
 dict(id='p1', seed=[10,58], pad=[8,3,8,3],
  jp='sha1:0fae180c90f29598313090ae103fb958cfa131ca',
  en="In network play, you can choose either Co-op Situations or Versus. Co-op Situations support up to 3 players, and Versus up to 4."),
 dict(id='coop', erase=[38,127,150,150], mode='rows', pol='light', box=[38,126,150,151], style='head', align='center', ink=[255,255,255],
  jp='sha1:88ce1963f029ecaaa71c46d8eee5a1d77623c670', en="Co-op Situation\nUp to 3 players"),
 dict(id='vs', erase=[245,127,290,150], mode='rows', pol='light', box=[243,126,292,151], style='label', align='center', ink=[255,255,255],
  jp='sha1:13ecd0a9e87ffb24ee27a7495cd6c00915a7c573', en="Versus\nUp to 4"),
 dict(id='p2', seed=[20,178], pad=[8,2,8,2], ink=[255,255,255],
  jp='sha1:a3c9eaf71a51bba7f9cbfd605bedabf55f73eeaa',
  en="In network play, the more players there are, the more G you earn at the end of a mission. Sortie with friends to earn G efficiently!"),
])

BARS = [('sha1:6d39a0a866e937c520f883cef8e4c8538254a3e8', "Host [[arr]] Creates a room, setting its name and player limit."),
        ('sha1:f64dd2381000d04c5deff21a9350f9ac9c2ce315', "Other members [[arr]] Join the room the host created."),
        ('sha1:f345d691ec93c0682121c3b7cd48f73e801ef486', "Once everyone has joined, all players return to the main menu."),
        ('sha1:54ef350c21fe23c24a1288b6ad3d5a30a8702f3e', "The host then chooses a Situation or a versus match.")]
P('tip04_01_00', hdr('sha1:9a24b56957192dbd7d714bc8d94e32ee56027d6d', "About Matching", 'net', 'charlotte') + [
 dict(id='p1', seed=[20,58], pad=[10,3,8,3],
  jp='sha1:e6c00127aed9cd95f96efc023c846c9834669e40',
  en="For both co-op and versus play, you start with network matching. Select NETWORK from the main menu. Here's how things go on the NETWORK screen."),
] + [dict(id='b%d' % i, erase=[17, 117 + 24 * i, 355, 133 + 24 * i], mode='rows', pol='light', box=[17, 116 + 24 * i, 355, 134 + 24 * i],
          style='head', align='center', ink=[255,255,255], jp=j, en=e) for i, (j, e) in enumerate(BARS)],
  imgs={'arr': [63,119,18,12]})

P('tip04_01_01', hdr('sha1:9a24b56957192dbd7d714bc8d94e32ee56027d6d', "About Matching", 'net', 'charlotte') + [
 dict(id='p1', seed=[10,60], pad=[10,4,8,4],
  jp='sha1:f11b8657f045a366d135b3e79eb1e71da5f5288f',
  en="Other members can't choose the Situation or versus match, but until the host decides where to sortie, they're free to shop at the Shop. Getting yourself in good condition before the destination is set is an important habit for any soldier.\n\nOnce you're ready, it's finally time to pick your unit and begin the mission! I wish you all the best of luck!"),
])

P('tip04_02_00', hdr('sha1:39b095f5c7281b51ecee07592f8f5aa10de09a15', "Co-op Situations", 'net', 'maureen') + [
 dict(id='p1', seed=[10,54], only_text=True, thr=50, pad=[12,4,10,4],
  jp='sha1:a74102ec8cacd66c6baab5589e8b688a2192be8b',
  en="I'll show you how to really enjoy network play! First up, co-op play in Situations.\n\nCo-op is just what it sounds like: a mode where you team up with friends to play each Situation. Too hard to clear alone? Want more G...? Then co-op play is the way to go!\n\nUp to three players can sortie together in co-op play."),
], notes='sha1:0c434d4553b972e3e043f130c7d2c405169045b0')

P('tip04_03_00', hdr('sha1:0cc09e32890d084a582cc77ceae67b1add3e9b3a', "A Chance to Revive!", 'net', 'maureen') + [
 dict(id='p1', seed=[20,56], pad=[6,1,6,1], align='center',
  jp='sha1:380e4a166a47c262e6723e6c6a589b0fa2b378e9', en="Once you sortie, things work almost the same as in solo play."),
 dict(id='check', seed=[22,88], keep=[[0,78,371,90]], pad=[10,3,8,1],
  jp='sha1:fb1ed043a463e98788d0c1d39ad7c3f927cf908f',
  en="However, your wingmen are your co-op partners, so you can't give them commands. ...Why not just call out orders to each other directly!"),
 dict(id='p2', seed=[14,130], pad=[10,3,8,3],
  jp='sha1:413060e0f284d005263a7f8f24a17682064da845',
  en="On the other hand, if your unit is shot down, the mission doesn't fail right away: if a friend rescues you, you can jump back into the fight! And when a friend goes down, hurry to help them! It'd be sad if you were always mean and then nobody helped when you fell. Play nice, everyone!"),
])

P('tip04_04_00', hdr("VS BATTLE", None, 'net', 'maureen') + [
 dict(id='p1', seed=[58,62], pad=[6,2,6,2], align='center',
  jp='sha1:7374642fc09211edbc77ae4885378e3e67f10ba7',
  en="A clash of warriors... a battle for pride!\nNext, let me explain versus battles.\nThere are several kinds."),
] + keyrow(0, [17,125], 'sha1:3acbe1254bc8ac54e3a724ee700b8baa769e2f69', "Battle", [47,124,352,136], 'sha1:65d77013993ae93f1e40fa2f2eaffa72147f5d15',
           "Compete to shoot down the most units within the set time.", tag_w=48)
  + keyrow(1, [17,138], 'sha1:69038774d947a71d7c69df7596d662cf2683ad55', "Score Battle", [16,137,352,179],
           'sha1:ece79e5429a8b624379005ca828a2b2a14851003',
           "Enjoy versus battles with various conditions. The conditions change how points are scored, but the basic rules are the same as Battle.", tag_w=68))

P('tip04_04_01', hdr("VS BATTLE", None, 'net', 'maureen') +
  keyrow(0, [18,56], 'sha1:4f0260126af0f792f99ee5ad6ca16bcab1b710d5', "Container Battle", [17,55,362,83],
         'sha1:18e0f5699115873da3bd0dbb2f3d8085f0db0053',
         "Carry the containers scattered across the battlefield to your area. Whoever collects the most within the time limit wins.")
  + keyrow(1, [18,85], 'sha1:4aa4caf094e79ed50fb390716962603705274647', "Kill Count Battle", [80,84,362,97], 'sha1:cd9409ecd729ef4c48256ae50d339d15d0cb27d5',
           "Compete for kills against hordes of enemies.", tag_w=92)
  + keyrow(2, [18,99], 'sha1:912820efe8e8e4a24c84273f87d3994d2cbb71cc', "Squad Battle (Squad vs. Squad)", [17,98,362,205],
           'sha1:d4726ecc67ddb15d1b924247fd6f9e5b80e18bf6',
           "A battle for two players only. Each player leads a squad, fighting with wingmen (COM) in tow. As in a regular Battle, kills and times shot down within the time limit decide the winner.\n\nThe key to winning a Squad Battle is how you command your wingmen. Think not just about attacking, but also about keeping your wingmen alive. It's a real test of your skill as a leader. Good luck!", tag_w=160))

P('tip05_00_00', hdr('sha1:2267da168a453747bf641565b6315dfe23b951fe', "About the Shop", 'shop', 'ellen') + [
 dict(id='p1', erase=[38,56,333,88], box=[38,56,333,88], align='center', **WM,
  jp='sha1:81fe4750344a39f61018ecd24a834acc26d86db4',
  en="Welcome! All our top picks are in stock today!\nSo next, let's talk about the Shop."),
 dict(id='p2', erase=[14,97,356,205], box=[20,97,352,205], **WM,
  jp='sha1:463e8c4354280405d619251bf6936129f1b74e09',
  en='At the Shop, you can buy items with the G you\'ve saved up from sorties: units, parts, skills, title words and more... You can also hire pilots and operators here. It\'s a fine shop that stocks literally "everything"!\n\n...That said, the selection is pretty thin at first. It grows steadily as you complete missions, Captain.'),
])

CHK = [(84,93,'sha1:65ae7a7feb50935c8c020348664c0bc54b0ab22c',"Clear a specific mission."),
       (98,108,'sha1:98b0377f24c2b3660df32b627fe52bd66c5a8955',"A pilot reaches a specific rank."),
       (113,123,'sha1:df2daca99ee3018678e15de3569a8db853296651',"Play time passes a set amount."),
       (129,138,'sha1:cb85a39bcbf7ad0b4943e30e5e27ec54bb36bf51',"An MS is used a set number of times."),
       (144,153,'sha1:bd7eaa73aff226873e6d856ee7824ce6fad1d86d',"You own a set number of one faction's MS."),
       (159,168,'sha1:0fa3e389b780477723ed22f3cc06b094c0fcf51d',"Total G earned passes a set amount.")]
P('tip05_00_01', hdr('sha1:2267da168a453747bf641565b6315dfe23b951fe', "About the Shop", 'shop', 'ellen') + [
 dict(id='p1', erase=[20,56,350,71], box=[20,55,350,72], align='center', **WM,
  jp='sha1:fdc2eaa3870a1c4eb35e4a58674f1a1a29ffb1b8', en="Now let's look at some of the conditions that add new items."),
] + [dict(id='c%d' % i, erase=[90, y0 - 1, 302, y1 + 2], box=[91, y0 - 4, 302, y1 + 1], lines_ok=True, period=1, jp=j, en=e, **WM)
     for i, (y0, y1, j, e) in enumerate(CHK)] + [
 dict(id='p2', erase=[40,180,328,205], box=[40,179,328,206], align='center', **WM,
  jp='sha1:a240642923879255db97ecfc71c840e3571e51ac',
  en="Meeting all sorts of other conditions also expands the Shop's selection. Try lots of things!"),
])

P('tip05_01_00', hdr('sha1:2c00874ea6cb5735f27d756110e5fa7f4484ae38', "About Development", 'shop', 'ellen') + [
 dict(id='p1', erase=[12,57,362,206], box=[18,57,358,206], pol='light', thr=40, ink=[255,255,255],
  jp='sha1:10d8ab9d214028f4a21cf1dd57c29f0f0b80d170',
  en="At the Shop, you can also develop MS and MA. What you have to do is very simple! Once you buy a blueprint, start by gathering the materials listed on it. Then assign Tune Points to the unit and fit it with the specified part. The research team handles developing the new unit from there!\n\nDeveloped units go on sale at the Shop as they are. ...Huh? Why don't we give them to you for free after you gathered the materials? Development costs a fortune! We can't afford to hand units out."),
])

P('tip06_00_00', hdr('sha1:362090c0f328e6c97406fcea0d397257743b7dd6', "About Options", 'option', 'ellen') + [
 dict(id='p1', seed=[30,56], pad=[8,2,8,2], align='center',
  jp='sha1:04b43c5f0a0f6e8c5d46598437f6e9dd7cfc377f',
  en="Next, the Options screen.\nYou can set the following items however you like."),
 lab('k0', [10,98], 'sha1:20dc27435f4a2427c9fb9f716c3c102590896049', "Controls"), lab('k1', [10,114], 'sha1:ca21bda349ecbb4ccd2735ab28da60b2439496e8', "Save/Load"),
 lab('k2', [10,150], 'sha1:809c3577fc067186bbf3882b26f071e6c3d44454', "Volume"), lab('k3', [10,168], "BGM", "BGM"), lab('k4', [10,185], 'sha1:517a4ab6c3abfabeea6a98e3d4940e6bd601c8d3', "Data Install"),
 dict(id='v0', erase=[103,97,366,110], box=[105,96,366,111], jp='sha1:44ac32c162a859c5b49ad48258edfbc763505e9c', en="Button configuration. Customize it to your liking."),
 dict(id='v1', erase=[103,114,366,127], box=[105,113,366,128], jp='sha1:e53a164f579ca8f7a5021291211c4ef3b81674ac', en="Save and load your data."),
 dict(id='v1b', erase=[103,128,366,143], keep=[[106,129,119,142]], box=[123,128,366,143], jp='sha1:32598d03c6155b25691cdbb104dcf3d6151d596b', en="Auto-save is also turned ON/OFF here."),
 dict(id='v2', erase=[103,149,366,162], box=[105,148,366,163], jp='sha1:acc141eef29b3d02caa82ff78fa4e83fb94a16eb', en="Adjust the volume of BGM, voices and SE."),
 dict(id='v3', erase=[103,167,366,180], box=[105,166,366,181], jp='sha1:2994670921805592ceb87e117e93f40de7efc9c6', en="Listen to and customize the BGM."),
 dict(id='v4', erase=[103,184,366,197], box=[105,183,366,198], jp='sha1:34e62e947660dadf253eaaf56ea0d90d4b395ccf', en="Turn it ON or OFF."),
])

P('tip06_00_01', hdr('sha1:362090c0f328e6c97406fcea0d397257743b7dd6', "About Options", 'option', 'ellen') + [
 lab('k0', [10,58], 'sha1:1afb29148191741bdbfbf03c528684187d902155', "Secrets"), lab('k2', [10,92], 'sha1:2d2154788b3c3cae6ebd6cb770cc2a53f8bec8b6', "Custom Sound"),
 dict(id='v0', erase=[103,57,366,70], box=[105,56,366,71], jp='sha1:6683121939dacc76487bc464c95417cbe71cb6bd', en="Turn each Secret feature ON or OFF."),
 dict(id='v1', erase=[103,74,366,87], box=[105,73,366,88], jp='sha1:99094ba882e8a7e7521d23038e3a38cdf7fe395e', en="That's this very page you're reading, Captain."),
 dict(id='v2', erase=[103,91,366,104], box=[105,90,366,105], jp='sha1:6edbfc0b16793ff0f3423ea284c00aab570bed50', en="Turn the Custom Sound feature ON or OFF."),
 dict(id='v2b', erase=[103,104,366,133], keep=[[106,104,119,117]], box=[105,104,366,133], first=18, valign='top',
  jp='sha1:3233058d88f3065e671479945e526f6ae5dd8e7f',
  en='This setting covers all tracks at once. To choose tracks individually, use "BGM"!'),
], notes="HOW TO key label is already English.")

P('tip06_01_00', hdr('sha1:f64764a545ccf902089c97a5964319d680fb8710', "What Is Custom Sound?", 'option', 'ellen') + [
 dict(id='p1', seed=[16,62], only_text=True, thr=30, keep=[[255,128,340,170]], clear=[[256,158,277,171]], pad=[12,4,10,4],
  jp='sha1:0d2b06bb4c51ef005656a0c93ab9bc93dce23a40',
  en="Play your favorite songs during the game, Captain!... That's the Custom Sound feature. You need to put the songs on your Memory Stick beforehand, but setting them up in the game is very easy.\n\nSee the manual for details.\nEnjoy your missions with your favorite music!"),
])

P('tip06_02_00', hdr('sha1:131a5cf8ec0a5ee384a0e0015346f6e4b01d7616', "What Are Secrets?", 'option', 'ellen') + [
 dict(id='p1', seed=[18,56], only_text=True, thr=30, pad=[12,4,12,4],
  jp='sha1:f92343946df20710bef17b6cd9cecd099ae0c2f6',
  en="I said Secrets are features you turn ON and OFF, but you're wondering what they actually are...?\n\nThen I'll let you in on a little!\n\nSecrets are rewards for clearing Situations. As you complete the Situations of each era and faction, they're revealed one by one.\n\nAs for what they do, I'll only say they lift various restrictions. Be sure to see for yourself, Captain."),
])
