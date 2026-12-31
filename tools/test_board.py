"""test_board.py: the public departures board, built as a split-flap board. Run: python3 test_board.py [DAY for a picture]"""
import sys,os,re,json,shutil,subprocess,threading,http.server,functools
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=D); H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_address[1]}/index.html'
bad=[];n=0
def ok(t,c,x=''):
    global n;n+=1
    if not c: bad.append(f'{t}: {str(x)[:260]}')
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':360,'height':740},device_scale_factor=2,reduced_motion='reduce'); g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e))); g.on('console',lambda m:m.type=='error' and errs.append(m.text))
    def at(day): g.goto(f'{U}?now={day}'); g.wait_for_selector('#next[aria-label]',timeout=8000); g.wait_for_timeout(150)
    A=lambda s:g.locator(s).evaluate_all("L=>L.map(e=>e.getAttribute('aria-label'))")          # what a row says
    F=lambda s:g.locator(s).evaluate_all("L=>L.map(e=>[...e.querySelectorAll('.f')].map(f=>f.dataset.c||' ').join('').trim())")   # what its tiles spell
    N=lambda:g.get_attribute('#next','aria-label')
    at('2026-12-27')
    ok('next departure is Frankfurt in 18 days','Frankfurt' in N() and 'in 18 days' in N(),N())
    ok('the big tiles spell it',F('#next .line')[:2]==['FRANKFURT','18 DAYS'],F('#next .line'))
    R=A('#board .row'); ok('every coming place is on the board',len(R)==25 and all(any(x in r for r in R) for x in('Singapore','Kuala Lumpur','Monaco','Valletta','Gdańsk','Benidorm','Chișinău','Wrocław','Stockholm','Tallinn','Tirana','Naples')),len(R))
    ok('the board is in date order',[r.split(',')[0] for r in R[:4]]==['Frankfurt','Singapore','Kuala Lumpur','Zurich'],R[:4])
    ok('the tiles spell date, place and days',F('#board .row')[0]=='14JANFRANKFURT    18' or ''.join(F('#board .row')[0].split())=='14JANFRANKFURT18',F('#board .row')[:2])
    ok('letters with accents are spelt in plain capitals',any('GDANSK' in x for x in F('#board .row')) and any('LODZ' in x for x in F('#board .row')),F('#board .row')[16:18])
    ok('a row says its full dates and its country number','15 to 19 January 2027' in R[1] and 'country 18' in R[1] and 'Germany' in R[0],R[:2])
    ok('September is on the board with its dates','24 to 26 September 2027' in R[21] and '26 to 28 September 2027' in R[22],R[21:])
    ok('countries: 16 now, 32 booked, of 197',g.get_attribute('#count','aria-label')=='16 countries visited, 32 once these trips are done, out of 197',g.get_attribute('#count','aria-label'))
    ok('nothing has landed yet',g.locator('#landed .row').count()==0 and not g.locator('#landed').is_visible())
    ok('only the next departure has its lamp blinking',g.locator('#board .row .lamp.next').count()==1 and g.locator('#board .row').first.locator('.lamp.next').count()==1)
    ok('no hotels, flights or bookings on a public page',not any(w in g.content() for w in('Novotel','ibis','Mercure','Pullman','Sofitel','FR1459','LH959','LX177')))
    ok('no sideways scroll on a small phone',g.evaluate('()=>document.documentElement.scrollWidth<=innerWidth'),g.evaluate('()=>document.documentElement.scrollWidth'))
    ok('tiles are big enough to read on a small phone',g.evaluate("()=>document.querySelector('#board .f').getBoundingClientRect().width")>=12.5,g.evaluate("()=>document.querySelector('#board .f').getBoundingClientRect().width"))
    g.locator('#board .row').nth(2).click(); g.wait_for_timeout(200); t=' '.join(g.inner_text('#info').split())
    ok('tapping a row shows its details in words','Kuala Lumpur' in t and 'Malaysia' in t and '19 to 23 January 2027' in t and 'country 19' in t.lower(),t)
    ok('the clock shows the time',g.evaluate("()=>/^\\d\\d:\\d\\d/.test(document.querySelector('#clock').textContent)"),g.inner_text('#clock'))
    at('2027-01-16')
    ok('while he is away it says where','Singapore' in N() and 'there now' in N().lower(),N())
    ok('a visited place moves to Arrivals',g.locator('#landed .row').count()==1 and 'Frankfurt' in A('#landed .row')[0] and 'landed' in A('#landed .row')[0].lower(),A('#landed .row'))
    ok('a new country counts the day he gets there',g.get_attribute('#count','aria-label').startswith('18 countries visited'),g.get_attribute('#count','aria-label'))
    ok('the lamp is steady where he is',g.locator('#board .row').first.locator('.lamp.here').count()==1)
    at('2027-02-10')
    ok('between trips the next one leads','Luxembourg' in N() and 'in 2 days' in N(),N())
    ok('six places landed by February',g.locator('#landed .row').count()==6,g.locator('#landed .row').count())
    ok('20 countries by then',g.get_attribute('#count','aria-label').startswith('20 countries'),g.get_attribute('#count','aria-label'))
    at('2027-02-11'); ok('the day before says tomorrow','tomorrow' in N().lower() and F('#next .line')[1]=='TOMORROW',[N(),F('#next .line')])
    at('2027-02-12'); ok('the first day counts as there','Luxembourg' in N() and 'there now' in N().lower(),N())
    at('2027-07-06')
    ok('after the July trip the next one is Stockholm','Stockholm' in N() and g.locator('#landed .row').count()==21 and g.get_attribute('#count','aria-label').startswith('29 ') and g.locator('#board .row').count()==4,N())
    ok('three-figure countdowns fit their tiles',F('#next .line')[1]=='80 DAYS' and ''.join(F('#board .row')[1].split()).endswith('82'),F('#board .row'))
    at('2026-12-27'); ok('a long wait fits too',''.join(F('#board .row')[22].split())=='26SEPTALLINN273',F('#board .row')[22])
    at('2027-12-05'); ok('when every trip is done the board says so',g.locator('#board .row').count()==0 and g.locator('#landed .row').count()==25 and g.get_attribute('#count','aria-label').startswith('32 ') and 'soon' in N().lower(),N())
    ok('no script errors',not errs,errs[:3])
    g.goto(U); g.wait_for_selector('#next[aria-label]',timeout=8000); ok('it works with the real clock too',bool(N()) and not errs,errs[:2])
    # with motion on, the tiles flip and then settle on the same words
    m=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2).new_page(); m.goto(f'{U}?now=2026-12-27'); m.wait_for_selector('#next[aria-label]'); m.wait_for_timeout(250)
    mid=m.evaluate("()=>[...document.querySelectorAll('#board .row')].slice(0,6).map(e=>[...e.querySelectorAll('.f')].map(f=>f.textContent||' ').join('')).join('|')"); m.wait_for_timeout(6500)
    end=m.evaluate("()=>[...document.querySelectorAll('#board .row')].map(e=>[...e.querySelectorAll('.f')].map(f=>f.textContent||' ').join('').replace(/\\s+/g,'')).join('|')")
    ok('with motion on the tiles start scrambled','14JANFRANKFURT' not in mid.replace(' ',''),mid[:80]); ok('and settle on the right words',end.startswith('14JANFRANKFURT18|15JANSINGAPORE19') and end.endswith('27NOVNAPLES335'),end[:60]+' … '+end[-20:])
    # sound: silent until someone asks, then the tiles clack
    sc=b.new_context(viewport={'width':390,'height':844}); sp=sc.new_page(); sp.add_init_script("window.__starts=0;window.__made=0;const C=window.AudioContext||window.webkitAudioContext;if(C){const o=C.prototype.createBufferSource;C.prototype.createBufferSource=function(){const n=o.call(this),st=n.start.bind(n);n.start=(...a)=>{window.__starts++;return st(...a)};return n};const W=function(...a){window.__made++;return new C(...a)};W.prototype=C.prototype;window.AudioContext=W}")
    sp.goto(f'{U}?now=2026-12-27'); sp.wait_for_selector('#next[aria-label]'); sp.wait_for_timeout(4500); S=lambda:sp.evaluate("()=>[window.__made,window.__starts,document.querySelector('#sound')&&document.querySelector('#sound').getAttribute('aria-pressed')]")
    ok('no sound is made until someone asks for it',S()==[0,0,'false'],S())
    ok('the sound button is big enough to tap',sp.evaluate("()=>{const r=document.querySelector('#sound').getBoundingClientRect();return Math.min(r.width,r.height)}")>=44)
    sp.click('#sound'); sp.wait_for_timeout(300); mid=sp.evaluate("()=>[...document.querySelectorAll('#board .row')].slice(0,3).map(e=>[...e.querySelectorAll('.f')].map(f=>f.textContent||' ').join('')).join('').replace(/\\s+/g,'')"); sp.wait_for_timeout(2600)
    ok('one tap turns the sound on',S()[0]==1 and S()[2]=='true',S()); ok('the board flips again so there is something to hear','14JANFRANKFURT18' not in mid,mid[:40]); ok('the tiles clack as they flip',S()[1]>12,S())
    sp.wait_for_timeout(4000); sp.click('#sound'); sp.wait_for_timeout(300); n1=S()[1]; sp.wait_for_timeout(900); ok('one more tap turns it off',S()[2]=='false' and S()[1]==n1,S())
    # adding a trip with the tool: one command, and the board works the rest out
    T2=os.path.join(D,'_t.html'); shutil.copy(os.path.join(D,'index.html'),T2); tool=[sys.executable,'-I',os.path.join(D,'tools','add_trip.py'),T2]; run=lambda *a:subprocess.run(tool+list(a),capture_output=True,text=True)
    r1=run('add','Oslo','Norway','NO','2027-11-03','2027-11-06'); r2=run('add','Lisbon','Portugal','PT','2027-07-10','2027-07-12')
    g.goto(U.replace('index.html','_t.html')+'?now=2026-12-27'); g.wait_for_selector('#next[aria-label]'); R=A('#board .row')
    ok('the tool adds a trip',r1.returncode==0 and r2.returncode==0 and len(R)==27,[r1.stdout[-120:],r1.stderr[-200:],len(R)])
    ok('a new trip lands in date order',[r.split(',')[0] for r in R[21:]]==['Lisbon','Stockholm','Tallinn','Oslo','Tirana','Naples'],[r.split(',')[0] for r in R[20:]])
    ok('a country he has been to gets no number, and later numbers hold','country' not in R[21] and 'country 30' in R[22] and 'country 31' in R[23],R[21:24])
    ok('a new country gets the next number by itself','country 32' in R[24] and 'country 33' in R[25] and 'country' not in R[26] and '33 once these trips are done' in g.get_attribute('#count','aria-label'),[R[24],g.get_attribute('#count','aria-label')])
    bad_=[run('add','Oslo','Norway','NO','2027-11-03','2027-11-06'),run('add','Novotel Oslo','Norway','NO','2027-12-01','2027-12-02'),run('add','Bergen FR1401','Norway','NO','2027-12-01','2027-12-02'),run('add','Rome','Italy','IT','2027-12-05','2027-12-01'),run('add','Rio de Janeiro Centro','Brazil','BR','2027-12-05','2027-12-09')]
    ok('it refuses a repeat, a hotel, a flight number, dates the wrong way round and a name too long for the tiles',all(r.returncode==1 and 'STOPPED' in r.stdout for r in bad_),[(r.returncode,r.stdout[:60]) for r in bad_])
    r3=run('remove','Lisbon','2027-07-10'); g.goto(U.replace('index.html','_t.html')+'?now=2026-12-27&again=1'); g.wait_for_selector('#next[aria-label]'); ok('a cancelled trip comes off',r3.returncode==0 and len(A('#board .row'))==26 and not any('Lisbon' in r for r in A('#board .row')),r3.stdout[-100:])
    os.remove(T2)
    if len(sys.argv)>1: m.goto(f'{U}?now={sys.argv[1]}'); m.wait_for_selector('#next[aria-label]'); m.wait_for_timeout(7000); m.screenshot(path='/tmp/board.png',full_page=True)
    b.close()
print(f'{n-len(bad)}/{n} passed'); [print(' FAIL',x) for x in bad]; sys.exit(1 if bad else 0)
