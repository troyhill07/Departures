"""add_trip.py: adds or removes a place on Troy's Departures Board. It changes the trips list inside index.html and nothing else.
   python3 -I add_trip.py index.html add "Oslo" "Norway" NO 2027-11-03 2027-11-06
   python3 -I add_trip.py index.html remove "Oslo" 2027-11-03
   python3 -I add_trip.py index.html list
One line per place he sleeps in or visits: its city, country, two-letter country code, first day and last day there.
The board works out the rest by itself: the order, the countdown, Arrivals, and which places are new countries (from "seen", the countries he has already been to).
Add "--new 1" only for a new nation inside a code that is already seen (Scotland or Northern Ireland, which are GB), and "--new 0" to stop a place counting.
This page is public: cities and dates only. Never a hotel, a flight number or a booking code."""
import sys,json,re,unicodedata,datetime as D
def stop(t): print('STOPPED: '+t+' Nothing was changed.'); sys.exit(1)
def plain(s): return re.sub(r'[^A-Z0-9 ]',' ',''.join(c for c in unicodedata.normalize('NFD',s.replace('ł','l').replace('Ł','L')) if not unicodedata.combining(c)).upper())
def day(t):
    try: return D.date.fromisoformat(t)
    except ValueError: stop(f'{t} is not a date like 2027-11-03.')
HOTEL=r'\b(novotel|ibis|mercure|pullman|sofitel|swiss[oô]tel|fairmont|mgallery|hotel|hilton|hyatt|marriott|inn|hostel|airbnb)\b'
def main(v):
    if len(v)<2: print(__doc__); return
    path,cmd,*a=v; new=None
    if '--new' in a: i=a.index('--new'); new=int(a[i+1]); a=a[:i]+a[i+2:]
    h=open(path,encoding='utf8').read(); m=re.search(r'(<script type="application/json" id="trips">\n)(.*?)(\n</script>)',h,re.S)
    if not m: stop('this file has no trips list.')
    d=json.loads(m[2]); R=d['rows']
    if cmd=='list':
        for r in R: print(r['from'],r['to'],r['city'],'|',r['land'],r['cc'])
        print(len(R),'places, countries seen:',' '.join(d.get('seen',[]))); return
    if cmd=='add':
        if len(a)!=5: stop('add needs: city, country, country code, first day, last day.')
        city,land,cc,f,t=a; f_,t_=day(f),day(t)
        if t_<f_: stop('the last day is before the first day.')
        if (t_-f_).days>60: stop('that is more than 60 days in one place.')
        if not re.fullmatch(r'[A-Z]{2}',cc): stop(f'{cc} is not a two-letter country code such as NO.')
        if re.search(HOTEL,city+' '+land,re.I): stop('that reads like a hotel. Cities and dates only, because the page is public.')
        if re.search(r'\b[A-Z]{1,3}\d{2,5}\b|\b(?=[A-Z0-9]*\d)(?=[A-Z0-9]*[A-Z])[A-Z0-9]{6}\b',city+' '+land): stop('that reads like a flight number or a booking code. Cities and dates only, because the page is public.')
        if len(plain(city).strip())>12: stop(f'{city} is {len(plain(city).strip())} letters and the tiles hold 12. Use a shorter name for the city.')
        if not plain(city).strip(): stop('the city has no letters the tiles can show.')
        if any(r['city']==city and r['from']==f for r in R): stop(f'{city} from {f} is already on the board.')
        r={'city':city,'land':land,'cc':cc,'from':f,'to':t}
        if new is not None: r['new']=new
        R.append(r); R.sort(key=lambda r:(r['from'],r['to'])); say=f'Added: {city}, {land}, {f} to {t}.'
    elif cmd=='remove':
        if len(a)!=2: stop('remove needs: city, first day.')
        k=[r for r in R if r['city']==a[0] and r['from']==a[1]]
        if len(k)!=1: stop(f'{a[0]} from {a[1]} is not on the board.')
        R.remove(k[0]); say=f'Removed: {a[0]}, {a[1]}.'
    else: stop('use add, remove or list.')
    head={k:v for k,v in d.items() if k!='rows'}
    body=json.dumps(head,ensure_ascii=False,separators=(',',':'))[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in R)+'\n]}'
    open(path,'w',encoding='utf8').write(h[:m.start(2)]+body+h[m.end(2):]); print(say,len(R),'places on the board. Now run tools/test_board.py, then save the page.')
main(sys.argv[1:])
