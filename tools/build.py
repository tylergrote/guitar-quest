"""Builds Guitar Quest from the stand-alone Piano Quest page.
usage: python3 build.py <piano index.html> <out dir>
Every replacement must match exactly the expected number of times, so engine changes in the piano game surface here as errors."""
import re, sys, os
SRC, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
s = open(SRC).read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, ('COUNT %d (want %d): ' % (c, n)) + old[:120]
    s = s.replace(old, new)

def rsub(pat, new, n=1, flags=0):
    global s
    s2, c = re.subn(pat, new, s, flags=flags)
    assert c == n, ('RCOUNT %d (want %d): ' % (c, n)) + pat[:120]
    s = s2

# ---------- content: ranks, quests, bingo, bosses, badges, monsters, months, shop, timer ----------
a = s.index('const RANKS=')
b = s.index('const PH=['); b = s.index('\n', b) + 1
s = s[:a] + open(os.path.join(HERE, 'content.js')).read() + s[b:]

# ---------- the tour map ----------
a = s.index('<svg id="map"')
b = s.index('\n</svg>\n</div>', a) + len('\n</svg>')
s = s[:a] + open(os.path.join(HERE, 'map.svg')).read().rstrip('\n') + s[b:]

# ---------- guitar crest (header, setup) ----------
GUITAR = ('<g transform="rotate(38 20 20)"><rect x="18.6" y="5" width="2.8" height="17" rx="1" fill="#2b1b47"/>'
          '<rect x="17" y="2" width="6" height="5.5" rx="1.6" fill="#2b1b47"/><path d="M17 3.6h-1.4M17 5.8h-1.4M23 3.6h1.4M23 5.8h1.4" stroke="#2b1b47" stroke-width="1.2" stroke-linecap="round"/>'
          '<circle cx="20" cy="24" r="6" fill="#fbf3ff"/><circle cx="20" cy="30.6" r="7.6" fill="#fbf3ff"/><circle cx="20" cy="26" r="2.3" fill="#2b1b47"/>'
          '<rect x="16.8" y="31.4" width="6.4" height="1.9" rx=".95" fill="#2b1b47"/></g>')
CREST = '<svg class="crest" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="12" fill="#ff6f91"/>' + GUITAR + '</svg>'
a = s.index('<svg class="crest"'); b = s.index('</svg>', a) + len('</svg>')
s = s[:a] + CREST + s[b:]
# the setup screen keeps the engine's <img src="art/crest.png">: Guitar Quest has its own painted crest

# ---------- fonts: a friendly rock poster face for headings ----------
rep('family=Cinzel:wght@600;700;800&', 'family=Lilita+One&')
rep('h1,h2,h3{font-family:Cinzel,Georgia,serif;font-weight:700', "h1,h2,h3{font-family:'Lilita One',Nunito,sans-serif;font-weight:400;letter-spacing:.01em")
rep('.mini .rk{font-family:Cinzel,Georgia,serif;', ".mini .rk{font-family:'Lilita One',Nunito,sans-serif;")
rep('#map .ln{font:700 20px Cinzel,Georgia,serif;', "#map .ln{font:400 23px 'Lilita One',Nunito,sans-serif;letter-spacing:.02em;")
rsub(r"font:(?:700|800) ([^;{}]*?)Cinzel,Georgia,serif", r"font:400 \1'Lilita One',Nunito,sans-serif", n=6)
rep('font-family:Cinzel,Georgia,serif;cursor:default', "font-family:'Lilita One',Nunito,sans-serif;cursor:default")
assert 'Cinzel' not in s, 'Cinzel left'

# ---------- names and titles ----------
rep('<title>Piano Quest</title>', '<title>Guitar Quest</title>')
rep('<meta name="apple-mobile-web-app-title" content="Piano Quest">', '<meta name="apple-mobile-web-app-title" content="Guitar Quest">')
rep('<span id="appName">Piano Quest</span>', '<span id="appName">Guitar Quest</span>')
rep("+' Piano Quest':'Piano Quest'", "+' Guitar Quest':'Guitar Quest'")
rep('<h2>Piano Quest</h2>', '<h2>Guitar Quest</h2>')
rep('<span id="rName">Musical Apprentice</span>', '<span id="rName">Garage Rocker</span>')

# ---------- separate storage from Piano Quest (same website, so same browser storage) ----------
rep("'pq-family'", "'gq-family'", n=3)
rep("const LSK='apq-state'", "const LSK='agq-state'")
rep("localStorage.getItem('apq-mute')", "localStorage.getItem('agq-mute')")
rep("localStorage.setItem('apq-mute'", "localStorage.setItem('agq-mute'")
rep("localStorage.getItem('pq-dev')", "localStorage.getItem('gq-dev')")
rep("localStorage.setItem('pq-dev',d)", "localStorage.setItem('gq-dev',d)")
rep("localStorage.getItem('apq-lock')", "localStorage.getItem('agq-lock')")
rep("localStorage.setItem('apq-lock'", "localStorage.setItem('agq-lock'")
rep("PK='pq-player:'+K", "PK='gq-player:'+K")
rep("window.__pqWho='pq-who:'+K;window.__pqRK='pq-roster:'+K;", "window.__pqWho='gq-who:'+K;window.__pqRK='gq-roster:'+K;")
# the first player's picture is the guitar girl
rep("const PID=window.__pqPlayer||'main',DEF_AV='a',", "const PID=window.__pqPlayer||'main',DEF_AV='b',")
assert not re.search(r"'a?pq-", s), 'piano storage key left'

# the family document says which game it belongs to
rep("pin:'',name:'',roll:null", "pin:'',name:'',app:'guitar',roll:null")
rep("s.arch=+s.arch||0;", "s.arch=+s.arch||0;s.app='guitar';")

# ---------- art: ChatGPT's painted files, with the guitar badges ----------
rep("...['tempo','memory','detective','drama','composer','comeback','repertoire','recording','explorer'].map(b=>'badge-'+b+'.png')];", "...BADGES.map(b=>'badge-'+b.id+'.png')];")

# ---------- glyphs for the new badges ----------
rep("const GLYPH={\n", """const GLYPH={
 pick:'<path d="M50 76C39 64 29 51 29 40c0-9 9-15 21-15s21 6 21 15c0 11-10 24-21 36Z" fill="currentColor"/>',
 wave:'<g fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M38 28v40M28 58l10 10 10-10M62 72V32M52 42l10-10 10 10"/></g>',
 note:'<g fill="currentColor"><ellipse cx="42" cy="67" rx="11" ry="8.5"/><rect x="49" y="26" width="5.5" height="42"/><path d="M54.5 26q17 6 17 21-5-9-17-11Z"/></g>',
 fork:'<g fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round"><path d="M41 24v26q0 9 9 9t9-9V24M50 59v19"/></g>',
""")

# music day icon (was a theater mask)
a = s.index("const MASK='"); b = s.index("';", a) + 2
s = s[:a] + """const MASK='<svg viewBox="0 0 24 24" aria-label="Music day"><circle cx="12" cy="12" r="11" fill="#8fb8ff"/><ellipse cx="9.5" cy="16.2" rx="3" ry="2.3" fill="#1e1233"/><rect x="11.6" y="5.5" width="1.7" height="11" fill="#1e1233"/><path d="M13.3 5.5q4.5 1.6 4.5 5.4-1.3-2.4-4.5-2.9Z" fill="#1e1233"/></svg>';""" + s[b:]

# ---------- timer ----------
rep('aria-pressed="true">30 min</button>', 'aria-pressed="true">15 min</button>')
rep('aria-pressed="false">Theater day · 15</button>', 'aria-pressed="false">Busy day · 8</button>')
rep('<p class="ph" id="tPhase">Warm-up quest</p><p class="muted" id="tDesc">Scales, technique or finger exercises</p></div><div class="clock" id="tClock">5:00</div>',
    '<p class="ph" id="tPhase">Warm-up</p><p class="muted" id="tDesc">Tune up and do your spider crawl</p></div><div class="clock" id="tClock">3:00</div>')

# ---------- music days (were theater days) ----------
rep('Mark today a theater day', 'Mark today a music day', n=2)
rep("'Undo theater day'", "'Undo music day'")
rep('Theater days count.', 'Music days count too: music class, a concert, or jamming with friends.')
rep("toast('3 theater days a week max. Break a leg!')", "toast('3 music days a week max. Rock on!')")
rep("toast('Break a leg tonight! Your streak is safe.')", "toast('Rock on! Today counts for your streak.')")

# ---------- tour words ----------
rep("'The realm missed you!'", "'The band missed you!'")
rep("'Daily goal reached! The whole realm is cheering.'", "'Daily goal reached! The crowd goes wild!'")
rep("'You reached the castle. Claim your Grand Maestro prize: '", "'You made it to the Stadium! Claim your Stadium Legend prize: '")
rep("'You reached the castle. Time to claim your Grand Maestro prize!'", "'You made it to the Stadium! Time to claim your Stadium Legend prize!'")
rep("'A new realm opens: '+REALMS[r]+'.'", "'Next stop on your tour: '+REALMS[r]+'.'")
rep("'Maestro star ★'", "'Gold record ★'")
rep("' · every new level earns a Maestro star'", "' · every new level earns a gold record'")
rep("'Your journey starts at the cottage. Log your first quest below!'", "'Your tour starts in the garage. Log your first quest below!'")
rep('<h2>Grand Maestro prize</h2>', '<h2>Stadium Legend prize</h2>')
rep("title:'Grand Maestro prize'", "title:'Stadium Legend prize'")
rep('placeholder="Musical tickets, a LEGO set, a day trip…"', 'placeholder="Concert tickets, a new guitar strap, a day trip…"')
rep('Piano bingo', 'Guitar bingo', n=2)
rep("Turn each big piece into a boss and beat it in six stages, one stage every other day. A parent or teacher judges the final battle, and a win is worth 150 XP.",
    "Turn each song your teacher gives you into a boss and beat it in six stages, one stage every other day. A parent or your teacher judges the final battle, and a win is worth 150 XP.")
rep('placeholder="Name of a piece you\'re learning"', 'placeholder="Name of a song you\'re learning"')
rsub(r"No bosses yet\. Summon one for each big piece you\\'re learning", r"No bosses yet. Summon one for each song you\\'re learning")
rep('<label for="bossName" class="sr">Piece name</label>', '<label for="bossName" class="sr">Song name</label>')
rep('For a great lesson, a recital or a fix.', 'For a great lesson, a show or a fix.')

# ---------- prizes (were treasure) ----------
rep('>Vault</button>', '>Prizes</button>')
rep('title="Vault (⌘5)"', 'title="Prizes (⌘5)"')
rep('>Treasure vault</h2>', '>Prize shop</h2>')
rep('>Your treasure tickets</h2>', '>Your prize tickets</h2>')
rep('No tickets yet. Redeem a treasure and it shows up here.', 'No tickets yet. Get a prize and it shows up here.')
rep('Name and coin price for each treasure.', 'Name and coin price for each prize.')
rep("title:'Redeem this treasure?'", "title:'Get this prize?'")
rep('Steady practice, 5 days a week, comes to about 140–150 coins (about $35–40) a month.', 'Steady practice, 15 minutes 5 days a week, comes to about 135–150 coins (about $35) a month.')

# ---------- words an 8-year-old reads on her own ----------
rep("Roll the d20 once a day for a surprise challenge. A natural 20 is a critical hit worth double XP.", "Roll the 20-sided die once a day for a surprise challenge. Roll a 20 for double XP!")
rep('Roll the d20">', 'Roll the 20-sided die">')
rep("Critical hit for double XP!", "You rolled a 20! Double XP!")
rep("You earn 1 coin for every 20 XP. Spending coins never lowers your rank, and coins roll over so you can save up for something big.",
    "You get 1 coin for every 20 XP. Spending coins never lowers your rank. Save up for something big!")
rep("Each bingo line earns 50 XP (up to 4 lines a week), and a full blackout board earns 100 more. Glowing squares are your closest bingo.",
    "Each bingo line earns 50 XP (up to 4 lines a week). Fill the whole board for 100 more! Glowing squares are your closest bingo.")
rep("Turn each song your teacher gives you into a boss and beat it in six stages, one stage every other day. A parent or your teacher judges the final battle, and a win is worth 150 XP.",
    "Each song your teacher gives you is a boss. Beat it in 6 stages, one stage every other day. A parent or your teacher judges the final battle. Win it for 150 XP!")
rep("toast('Whoa, too fast! Really play it, then tap Hit.')", "toast('Too fast! Play it for real, then tap Hit.')")
rep("Tap Hit each time you play it cleanly.", "Play it, then tap Hit. Do it again for the next hit.")
# an 8-year-old taps every badge: keep Dad's approval list short
rep("{label:'Okay',cls:'pri'}]});break}\n  modal({title:'Claim '+bd.n+'?'", "{label:'Okay',cls:'pri'}]});break}\n  if(Object.keys(S.pendB).length>=2){SND.soft();toast('You have 2 badges waiting for a parent. Show them first!');break}\n  modal({title:'Claim '+bd.n+'?'")

# ---------- pop-up monsters name chords from her list ----------
rep("W.ch[c.c][0]+(st==='fight'?", "wtext(c)+(st==='fight'?")
rep("pin:'',name:'',app:'guitar',roll:null", "pin:'',name:'',app:'guitar',chords:null,roll:null")
rep("s.arch=+s.arch||0;s.app='guitar';", "s.arch=+s.arch||0;s.app='guitar';s.chords=Array.isArray(s.chords)?s.chords.map(x=>String(x).trim().slice(0,14).trim()).filter(Boolean).slice(0,12):null;if(s.chords&&!s.chords.length)s.chords=null;")
rep('<h3>Reward shop</h3>', """<h3>Her chords</h3><p class="muted small">Pop-up monsters ask her to strum chords from this list. Put the chords she knows, separated by commas.</p>
 <div class="frow"><input id="chordsIn" maxlength="140" value="${esc(herChords().join(', '))}" aria-label="Her chords"><button class="btn" data-act="pp-chords">Save</button></div>
 <h3>Reward shop</h3>""")
rep(" case 'pp-goal':{", """ case 'pp-chords':{const L=$('#chordsIn').value.split(',').map(x=>x.trim().slice(0,14).trim()).filter(Boolean).slice(0,12);if(!L.length){toast('Add at least one chord.');break}act(()=>{S.chords=L},{parent:true});renderParent();toast('Saved: '+L.join(', '));break}
 case 'pp-goal':{""")
rep("toast(mx===1?'Warm-ups count once a day. Pick another quest!'", "toast(mx===1?'That one counts once a day. Pick another quest!'")

# ---------- tuner (microphone, only while open) ----------
s = s.replace("function sideFor(", open(os.path.join(HERE, 'tuner.js')).read() + "function sideFor(", 1)
rep('<button class="btn ghost" data-act="t-stop">Reset</button></div>', '<button class="btn ghost" data-act="t-stop">Reset</button><button class="btn" data-act="tuner">Tuner</button></div>')
TSTR_BTNS = ''.join('<button data-act="tn-str" data-i="%d" aria-pressed="false" aria-label="String %d, %s"><b>%d</b><span>%s</span></button>' % (i, n, l, n, l) for i, (n, l) in enumerate([(6,'E'),(5,'A'),(4,'D'),(3,'G'),(2,'B'),(1,'E')]))
rep('<div class="ov" id="parentOv" hidden>', """<div class="ov" id="tunerOv" hidden><div class="mbox" role="dialog" aria-modal="true" aria-labelledby="tnTitle"><div class="th"><h2 id="tnTitle">Tuner</h2><button class="ib" data-act="tn-close" aria-label="Close tuner">×</button></div>
 <div id="tnBody"><div class="tnm" id="tnMeter"><div class="tnneedle" id="tnNeedle"></div></div><div class="tnlab"><span>Too low</span><span>Just right</span><span>Too high</span></div>
 <p class="tnnote" id="tnNote">…</p><p class="tnsay" id="tnSay" aria-live="polite">Tap Start, then pluck one string at a time.</p>
 <div class="tnstr" id="tnStr">""" + TSTR_BTNS + """</div><p class="muted small" id="tnCount" style="text-align:center">0 of 6 strings in tune</p>
 <div id="tnAll" hidden style="text-align:center"><p><b>All 6 strings are in tune!</b></p><button class="btn pri" data-act="tn-log">Log it: Tune your guitar</button></div>
 <div class="row" style="justify-content:center"><button class="btn pri" data-act="tn-start" id="tnGo">Start listening</button><span id="tnLive" class="tnlive" hidden>Listening</span></div>
 <p class="muted small">Pluck one string and let it ring. Tap a string above to tune just that one. Turn pegs slowly; a grown-up can help. The tuner only listens while this is open, and nothing is recorded.</p></div></div></div>
<div class="ov" id="parentOv" hidden>""")
rep('</style>\n\n<div class="ov" id="modal"', """.tnm{position:relative;width:min(300px,80vw);height:min(150px,40vw);margin:8px auto 0;border-radius:300px 300px 0 0;overflow:hidden;background:conic-gradient(from -60deg at 50% 100%,#ff6f91 0deg 51.6deg,#7fe3c4 51.6deg 68.4deg,#ff6f91 68.4deg 120deg,transparent 120deg)}
.tnm::after{content:'';position:absolute;left:50%;bottom:0;width:72%;height:72%;transform:translateX(-50%);border-radius:300px 300px 0 0;background:var(--panel)}
.tnm.ok{filter:drop-shadow(0 0 14px #7fe3c4)}
.tnneedle{position:absolute;left:50%;bottom:0;width:6px;height:94%;border-radius:3px;background:var(--ink);transform-origin:50% 100%;transform:translateX(-50%);transition:transform .12s linear;z-index:1}
.tnlab{display:flex;justify-content:space-between;width:min(300px,80vw);margin:4px auto 0;font-size:13px;color:var(--muted)}
.tnnote{text-align:center;font:400 30px 'Lilita One',Nunito,sans-serif;margin:8px 0 0}.tnsay{text-align:center;font-weight:800;font-size:18px;min-height:2.6em;margin:4px 0 10px}
.tnstr{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin:0 0 6px}
.tnstr button{min-height:56px;border-radius:14px;border:2px solid var(--line);background:var(--panel2);color:var(--ink);display:grid;place-items:center;font:800 15px Nunito,sans-serif;cursor:pointer}
.tnstr button b{font-size:20px}.tnstr button span{font-size:13px;color:var(--muted)}
.tnstr button.sel{border-color:var(--gold)}.tnstr button.ok{background:#1f5a4a;border-color:#7fe3c4}.tnstr button.ok span::after{content:' ✓';color:#7fe3c4}
.tnlive{align-self:center;font-weight:800;color:var(--mint)}.tnlive::before{content:'';display:inline-block;width:10px;height:10px;border-radius:50%;background:#ff6f91;margin-right:8px;animation:tnp 1s ease-in-out infinite}@keyframes tnp{50%{opacity:.25}}
</style>

<div class="ov" id="modal\"""")
rep(" case 'pp-chords':{", """ case 'tuner':openTuner();break;
 case 'tn-start':tnStart();break;
 case 'tn-close':$('#tunerOv').hidden=true;break;
 case 'tn-str':{const i=+b.dataset.i;TN.lock=TN.lock===i?-1:i;TN.hold=0;TN.last=[];tnRender(null);break}
 case 'tn-log':{$('#tunerOv').hidden=true;const q=document.querySelector('[data-act=q][data-id=tune]');if(q)q.click();break}
 case 'pp-chords':{""")

# ---------- listening in monster battles (microphone only while she taps Listen) ----------
s = s.replace("function sideFor(", open(os.path.join(HERE, 'listen.js')).read() + "function sideFor(", 1)
rep(' <div id="wTimeWrap" hidden>', ' <div id="wLs" class="wls" hidden><button class="btn" data-act="w-listen" id="wLsBtn">Listen with the mic</button><p id="wLsTxt" aria-live="polite"></p></div>\n <div id="wTimeWrap" hidden>')
rep(" const tw=$('#wTimeWrap');tw.hidden=st!=='fight';", " const tw=$('#wTimeWrap');tw.hidden=st!=='fight';$('#wLs').hidden=!(st==='fight'&&lsRule(c)&&(S.listen||'easy')!=='off');if(st!=='fight'&&LS.on)lsStop();")
rep("wtext(c)+(st==='fight'?'. Play it, then tap Hit. Do it again for the next hit.'", "wtext(c)+(st==='fight'?(lsRule(c)&&(S.listen||'easy')!=='off'?'. Tap Listen and play it, or tap Hit when you do.':'. Play it, then tap Hit. Do it again for the next hit.')")
rep(" case 'tuner':openTuner();break;", " case 'w-listen':if(LS.on)lsStop();else lsStart();break;\n case 'tuner':openTuner();break;")
rep("pin:'',name:'',app:'guitar',chords:null,roll:null", "pin:'',name:'',app:'guitar',chords:null,listen:'easy',roll:null")
rep("s.arch=+s.arch||0;s.app='guitar';", "s.arch=+s.arch||0;s.app='guitar';s.listen=['easy','medium','off'].includes(s.listen)?s.listen:'easy';")
rep("""<div class="frow"><input id="chordsIn" maxlength="140" value="${esc(herChords().join(', '))}" aria-label="Her chords"><button class="btn" data-act="pp-chords">Save</button></div>""",
    """<div class="frow"><input id="chordsIn" maxlength="140" value="${esc(herChords().join(', '))}" aria-label="Her chords"></div>
 <p class="muted small">During a chord battle she can tap Listen: the microphone counts her strums and checks the chord. Easy forgives buzzing and muted strings (6 of 10 strums sounding right is enough). Medium wants 8 of 10. The Hit button always works too.</p>
 <div class="frow"><label class="fl">Listening<select id="lsIn">${[['easy','Easy (beginner)'],['medium','Medium'],['off','Off']].map(([v,l])=>`<option value="${v}"${(S.listen||'easy')===v?' selected':''}>${l}</option>`).join('')}</select></label><button class="btn" data-act="pp-chords" style="align-self:end">Save</button></div>""")
rep("act(()=>{S.chords=L},{parent:true});renderParent();toast('Saved: '+L.join(', '));", "const lv=$('#lsIn').value;act(()=>{S.chords=L;S.listen=['easy','medium','off'].includes(lv)?lv:'easy'},{parent:true});renderParent();toast('Saved: '+L.join(', ')+' · listening '+lv);")
rep(".tnm{position:relative;", ".wls{margin:6px 0 8px}#wLsBtn.on{border-color:var(--mint);color:var(--mint)}#wLsTxt{min-height:1.4em;margin:6px 0 0;font-weight:800}\n.tnm{position:relative;")

# ---------- checks: nothing piano or fantasy left in what she reads ----------
left = [w for w in ['piano','Piano','realm','Realm','castle','Castle','Maestro','cottage','Cottage','theater day','Theater day','treasure','Treasure','Broadway','sight-read','Sight-read','pedal','keyboard','Keyboard']
        if w in s]
assert not left, 'left: %r' % left
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w').write(s)
print('guitar index.html', len(s), 'bytes')

# ---------- cloud.js: the piano file with this game's name and storage key ----------
c = open(os.path.join(os.path.dirname(os.path.abspath(SRC)), 'cloud.js')).read()
for a, b in [("const APP = 'piano';", "const APP = 'guitar';"), ("const FAMILY = 'pq-family';", "const FAMILY = 'gq-family';"),
             ("(a guitar link in Piano Quest, say)", "(a piano link in Guitar Quest, say)")]:
    assert c.count(a) == 1, a
    c = c.replace(a, b)
open(os.path.join(OUT, 'cloud.js'), 'w').write(c)
print('guitar cloud.js', len(c), 'bytes')
