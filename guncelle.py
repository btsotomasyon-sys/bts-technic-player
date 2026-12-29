# Uydu frekans tablosunu ve kanal adreslerini yeniler. Her hafta GitHub'da kendiliğinden çalışır.
# Frekans kaynağı: github.com/ciefp/ciefpsettings-enigma2, Nilesat: nilesat.txt
# Kullanım: python3 guncelle.py <ciefp klasörü> [iptv-org tr.m3u]
import re,json,sys,os,glob,collections,unicodedata,subprocess
B=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(B,'kanallar.json')
def nz(x):
    x=x.lower().replace('ı','i').replace('ş','s').replace('ç','c').replace('ğ','g').replace('ö','o').replace('ü','u')
    x=unicodedata.normalize('NFKD',x); x=''.join(c for c in x if not unicodedata.combining(c))
    x=re.sub(r'\(.*?\)|\[.*?\]','',x); x=re.sub(r'\b(hd|sd|fhd|uhd|4k|tv|kanali|channel)\b','',x); return re.sub(r'[^a-z0-9]','',x)

def oku(k):
    f=glob.glob(os.path.join(k,'*motor*','lamedb'))[0]; L=open(f,encoding='utf8',errors='replace').read().split('\n'); T={}; S=[]; i=L.index('transponders')+1
    while L[i]!='end':
        d=L[i+1].strip()
        if d.startswith('s '): p=d[2:].split(':'); T[L[i].strip()]=dict(f=round(int(p[0])/1000),sr=round(int(p[1])/1000),pol='HVLR'[int(p[2])],pos=int(p[4]))
        i+=3
    i=L.index('services')+1
    while i+2<len(L) and L[i]!='end':
        a=L[i].split(':'); t=T.get(':'.join(a[1:4]))
        if t: S.append(dict(t,n=L[i+1],type=int(a[4]),ca='C:' in L[i+2]))
        i+=3
    return S
S=oku(sys.argv[1]); D=json.load(open(OUT,encoding='utf8')); eski=json.dumps(D,sort_keys=True); ch=D['channels']; NT=''
for l in open(os.path.join(B,'nilesat.txt'),encoding='utf8'):
    if l.startswith('#'): NT=l; continue
    p=l.strip().split('|')
    if len(p)==4: S+=[dict(f=int(p[0]),pol=p[1],sr=int(p[2]),pos=-70,n=n.strip(),type=1,ca=False) for n in p[3].split(';')]
S=[s for s in S if not(s['pos']==-70 and s['type']!=1)]
if len(sys.argv)>2: # aynı kanalın aynı sunucudaki adresi değiştiyse yenisi alınır
    n='';M=collections.defaultdict(list)
    for l in open(sys.argv[2],encoding='utf8'):
        l=l.strip()
        if l.startswith('#EXTINF'): n=re.sub(r'\s*[\(\[].*','',l.rsplit(',',1)[-1]).strip()
        elif l.startswith('http'): M[nz(n)].append(l)
    for c in ch:
        if c['lang'] in('tr','ku') and c.get('v0') and c.get('url'):
            y=[u for u in M.get(nz(c['name']),[]) if u.split('/')[2]==c['owner']]
            if y and c['url'] not in y: print('adres değişti:',c['name']); c['url']=y[0]
ak={'szctv':'sozcu','tv2':'teve2','a2':'a2','now':'now','showhd':'show','show':'show','star':'star','haberturk':'haberturk','cnnturk':'cnnturk','tgrthabersd':'tgrthaber','saudichannel':'saudi','alsaudiya':'saudi','bloomberght':'bloomberght','yenikocaeli':'','flash':'','aljazeerachannel':'','france24hdenfrancais':'france24francais','dasersteHD':'daserste','mbc1':'mbc1','swrbwhd':'swrbw','asharqnewschannel':'الشرق'}
ar={'omangeneral':'OMAN TV','aljazeeraenglish':'Al Jazeera English','aljazeeradocumentary':'الجزيرة الوثائقية','alarabiya':'العربية','alarabiyabusiness':'العربية Business','skynewsarabia':'سكاي نيوز عربية','asharqnews':'الشرق للأخبار','aljazeera':'الجزيرة','aljazeeramubasher':'الجزيرة مباشر','aljazeerachannel':'الجزيرة','france24enfrancais':'France 24 Français','france24arabic':'France 24 عربي','france24inarabic':'France 24 عربي','france24english':'France 24 English','france24inenglish':'France 24 English','dwarabic':'DW عربية','dwarabia':'DW عربية','alarabiyaalhadath':'Al Hadath','bloombergeurope':'Bloomberg TV Europe','wdrkoln':'WDR','wdrkoeln':'WDR','ndrfsnds':'NDR','ndrfshh':'NDR','rudaw':'Rudaw TV','trtspor':'TRT Spor','trt3spor':'TRT Spor','trteba':'TRT EBA Ortaokul','dwrussian':'DW Русский','dwespanol':'DW Español','euronewsenglish':'Euronews English','euronewsgerman':'Euronews Deutsch','euronewsitalian':'Euronews Italiano','euronewsfrench':'Euronews Français','euronewsrussian':'Euronews Русский','euronewsspanish':'Euronews Español','africanewsenglish':'Africanews English','africanewsfrench':'Africanews Français','flash':'Flash Haber TV','ordualtas':'Altas TV','nr1turk':'','swrbw':'SWR BW','mdrsanhalt':'MDR S-Anhalt','alaraby':'','artefrancais':'','zdfneo':'ZDFneo','eurod':'Euro D','ht':'','bloomberg':'','trtarabi':'TRT Arabi','trtarabic':'TRT Arabi','kanaldanadolu':''}
ix={}
for i,c in enumerate(ch): ix.setdefault(nz(c['name']) or c['name'],[]).append(i)
nm={c['name']:i for i,c in enumerate(ch)}
LG={'turksat':{'tr','ku','ar','en','az','ru'},'hotbird':{'en','fr','de','it','ar','ru','ku','es'},'astra':{'de','en','fr','ar','es'},'badr':{'ar','en','fr','ku'},'nilesat':{'ar','en','fr'}}
junk=re.compile(r'trigger|^epg |dvbssu|ssu|^prd ?\d|^test|irdeto|^dt ?\d|^dmdu|^pid|^suspend|replacement|^\d+$|feed|^\.+$|^sid|^service|promo|barker|^hm\d|cam - oad|^bu_t',re.I)
adult=re.compile(r'xxx|sex|porn|erot|hustler|playboy|brazzers|dorcel|redlight|babe|adult|hot ?tv|hotclub|penthouse|private|vivid|blue ?hustl|^xxl$|x-?mo|dusk|reality king|eros|venus|passion|fetish|spice|naughty|leo tv|satisf|girls|lust|superone|super one|boobs|milf|cento ?x|frenchlover|pink',re.I)
P={'turksat':420,'hotbird':130,'astra':192,'badr':260,'nilesat':-70}; fr={}; cut=collections.Counter()
for sid,pos in P.items():
    T={}
    for s in S:
        if s['pos']!=pos or s['type'] in(2,10,12): continue
        n=s['n'].strip()
        if not n or junk.search(n): continue
        if adult.search(n): continue
        k=nz(n); i=None
        if k.startswith('france24'):
            q=n.lower(); i=nm['France 24 Français'] if 'fran' in q[8:] else nm['France 24 English'] if re.search('angl|engl',q) else nm['France 24 عربي'] if 'arab' in q or sid=='nilesat' else None
        elif k in ar and ar[k]: i=nm.get(ar[k])
        if i is None and k:
            for j in ix.get(ak.get(k) or k,[]):
                if ch[j]['lang'] in LG[sid]: i=j; break
        if i is not None and ch[i]['lang']=='tr' and sid!='turksat' and not ch[i]['name'].startswith('TRT'): i=None
        t=T.setdefault((s['f'],s['pol'],s['sr']),{}); 
        if n in t: continue
        t[n]=[n,1 if s['ca'] else 0]+([i] if i is not None else [])
        if i is not None and sid not in ch[i]['sat']: ch[i]['sat'].append(sid)
    fr[sid]=[[f,p,sr,list(v.values())] for (f,p,sr),v in sorted(T.items())]
def ek(f,p,sr,n,i):
    t=next((t for t in fr['turksat'] if t[0]==f and t[1]==p),None)
    if not t: t=[f,p,sr,[]]; fr['turksat'].append(t); fr['turksat'].sort(key=lambda t:t[0])
    if not any(x[0]==n for x in t[3]): t[3].append([n,0,nm[i]])
ek(12053,'H',27500,'ATV HD','ATV'); ek(12329,'H',6666,'NOW HD','NOW'); ek(12336,'H',5520,'NOW','NOW')
for t in fr['turksat']:
    for x in t[3]:
        if x[0]=='TV 100 HD' and len(x)==2: x.append(nm['tv100'])

n={k:sum(len(t[3]) for t in v) for k,v in fr.items()}; print(n)
if n['turksat']<250 or n['hotbird']<500 or n['astra']<400 or n['badr']<120: sys.exit('Tablo eksik geldi, eski veri korundu.')
D.update(channels=ch,freq=fr)
if json.dumps(D,sort_keys=True)==eski: print('değişiklik yok'); sys.exit()
try: t=subprocess.run(['git','-C',sys.argv[1],'log','-1','--format=%cs'],capture_output=True,text=True).stdout.strip()
except OSError: t=''
import datetime; D.update(updated=datetime.date.today().isoformat(),freqDate=t or D.get('freqDate',''))
json.dump(D,open(OUT,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print('güncellendi',len(ch),'kanal')
