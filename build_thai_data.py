#!/usr/bin/env python3
"""代表的なタイ音楽家のApple Music公開カタログを取得してartists.jsonを作る。"""
import argparse, json, re, subprocess, time, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT=Path(__file__).parent; OUT=ROOT/"data/artists.json"

# name|検索名|開始年|種別|ジャンルタグ（複数はカンマ）
RAW="""
สุรพล สมบัติเจริญ|Suraphol Sombatcharoen|1953|person|luk thung
ผ่องศรี วรนุช|Phongsri Woranuch|1955|person|luk thung
ไวพจน์ เพชรสุพรรณ|Waiphot Phetsuphan|1960|person|luk thung
สังข์ทอง สีใส|Sangthong Seesai|1965|person|luk thung
สายัณห์ สัญญา|Sayan Sanya|1970|person|luk thung
ยอดรัก สลักใจ|Yodrak Salakjai|1975|person|luk thung
พุ่มพวง ดวงจันทร์|Pumpuang Duangjan|1977|person|luk thung
สุนารี ราชสีมา|Sunaree Ratchasima|1983|person|luk thung
ศิริพร อำไพพงษ์|Siriporn Ampaipong|1981|person|luk thung,mor lam
จินตหรา พูนลาภ|Jintara Poonlarp|1987|person|luk thung,mor lam
พรศักดิ์ ส่องแสง|Phonsak Songsaeng|1981|person|mor lam,luk thung
เฉลิมพล มาลาคำ|Chalermpol Malakham|1985|person|mor lam
ไมค์ ภิรมย์พร|Mike Piromporn|1995|person|luk thung
ต่าย อรทัย|Tai Orathai|1999|person|luk thung
มนต์แคน แก่นคูน|Monkan Kankoon|1991|person|luk thung,mor lam
หญิงลี ศรีจุมพล|Yinglee Srijumpol|2012|person|luk thung
ลำไย ไหทองคำ|Lamyai Haithongkham|2016|person|luk thung
กระต่าย พรรณนิภา|Kratai Pannipa|2017|person|luk thung
บานเย็น รากแก่น|Banyen Rakkaen|1965|person|mor lam
ฉวีวรรณ ดำเนิน|Chawiwan Damnoen|1961|person|mor lam
ดาว บ้านดอน|Dao Bandon|1970|person|mor lam
ฮันนี่ ศรีอีสาน|Honey Sri-Isan|1991|person|mor lam
รัสมี เวระนะ|Rasmee Isan Soul|2012|person|mor lam,indie
The Paradise Bangkok Molam International Band|The Paradise Bangkok Molam International Band|2012|group|mor lam,world
สุนทราภรณ์|Suntaraporn|1939|group|thai popular song
ดิ อิมพอสซิเบิ้ล|The Impossibles Thailand|1966|group|string,rock
แกรนด์เอ็กซ์|Grand Ex Thailand|1970|group|string,pop
ดิ อินโนเซ้นท์|The Innocent Thailand|1976|group|string,pop
เรวัต พุทธินันทน์|Rewat Buddhinan|1977|person|string,pop
เบิร์ด ธงไชย|Bird Thongchai|1986|person|pop,string
อัสนี-วสันต์|Asanee Wasan|1986|group|rock,pop
คริสติน่า อากีล่าร์|Christina Aguilar Thailand|1990|person|pop,dance
ใหม่ เจริญปุระ|Mai Charoenpura|1988|person|pop,rock
มาช่า วัฒนพานิช|Marsha Vadhanapanich|1991|person|pop
เจ เจตริน|J Jetrin|1991|person|pop,dance
ทาทา ยัง|Tata Young|1995|person|pop,dance
นัท มีเรีย|Nat Myria|1996|person|pop
ปาล์มมี่|Palmy|2001|person|pop
ดา เอ็นโดรฟิน|Da Endorphine|2004|person|pop,rock
ลุลา|Lula Thailand|2004|person|pop
แสตมป์ อภิวัชร์|Stamp Apiwat|2005|person|pop,singer-songwriter
อะตอม ชนกันต์|Atom Chanakan|2015|person|pop
นนท์ ธนนท์|NONT TANONT|2012|person|pop
อิ้งค์ วรันธร|INK WARUNTORN|2015|person|pop,synthpop
โบกี้ไลอ้อน|BOWKYLION|2016|person|pop
วี วิโอเลต วอเทียร์|Violette Wautier|2013|person|pop,indie
บิวกิ้น|Billkin|2017|person|t-pop
พีพี กฤษฏ์|PP Krit|2017|person|t-pop
เจฟ ซาเตอร์|Jeff Satur|2015|person|t-pop
มิลลิ|MILLI|2019|person|hip hop,t-pop
คาราวาน|Caravan Thailand|1974|group|phleng phuea chiwit,folk
คาราบาว|Carabao|1981|group|phleng phuea chiwit,rock
พงษ์สิทธิ์ คำภีร์|Pongsit Kampee|1987|person|phleng phuea chiwit,rock
มาลีฮวนน่า|Maleehuana|1991|group|phleng phuea chiwit,folk
ไททศมิตร|TaitosmitH|2018|group|phleng phuea chiwit,rock
เสก โลโซ|Sek Loso|1996|person|rock
โลโซ|Loso|1994|group|rock
หิน เหล็ก ไฟ|Stone Metal Fire Thailand|1993|group|heavy metal,rock
ไมโคร|Micro Thailand|1983|group|rock
นูโว|Nuvo Thailand|1988|group|pop rock
โมเดิร์นด็อก|Moderndog|1992|group|alternative rock,indie
ซิลลี่ ฟูลส์|Silly Fools|1996|group|alternative rock
บิ๊กแอส|Big Ass Thailand|1997|group|rock
บอดี้สแลม|Bodyslam|2002|group|rock
พาราด็อกซ์|Paradox Thailand|1996|group|alternative rock
แคลช|Clash Thailand|2001|group|rock
ลาบานูน|Labanoon|1998|group|rock
สล็อตแมชชีน|Slot Machine Thailand|2004|group|rock
ค็อกเทล|Cocktail Thailand|2002|group|rock
เรโทรสเปกต์|Retrospect Thailand|2001|group|rock,metal
โปเตโต้|Potato Thailand|2001|group|rock
เคลียร์|Klear Thailand|2004|group|pop rock
บอย โกสิยพงษ์|Boyd Kosiyabong|1994|person|pop,bakery music
โจอี้ บอย|Joey Boy|1994|person|hip hop
ไทเทเนียม|Thaitanium|2000|group|hip hop
กอล์ฟ ฟักกลิ้ง ฮีโร่|F.HERO|2003|person|hip hop
ยังโอม|YOUNGOHM|2015|person|hip hop
URBOYTJ|URBOYTJ|2010|person|hip hop,pop
D Gerrard|D Gerrard|2017|person|hip hop,pop
สครับบ์|Scrubb|2000|group|indie pop
พอส|Pause Thailand|1996|group|pop,indie
โซล อาฟเตอร์ ซิกซ์|Soul After Six|1995|group|soul,pop
พีโอพี|P.O.P Thailand|1998|group|indie pop
โพลีแคท|Polycat|2007|group|synthpop,indie
เดอะทอยส์|The Toys Thailand|2015|person|pop,indie
ภูมิ วิภูริศ|Phum Viphurit|2014|person|indie pop
เซฟแพลนเน็ต|Safeplanet|2015|group|indie rock
ทรีแมนดาวน์|Three Man Down|2013|group|pop rock,t-pop
ทิลลี่เบิร์ดส์|Tilly Birds|2011|group|alternative rock,t-pop
เดปท์|Dept Thailand|2018|group|indie pop
ยัวร์มู้ด|YourMOOD|2020|person|indie pop
บีเอ็นเคโฟร์ตีเอต|BNK48|2017|group|idol,t-pop
โฟร์อีฟ|4EVE|2020|group|idol,t-pop
พิกซี่|PiXXiE|2021|group|idol,t-pop
พร็อกซี|PROXIE|2022|group|idol,t-pop
ทรินิตี้|TRINITY Thailand|2019|group|idol,t-pop
บัส|BUS because of you i shine|2023|group|idol,t-pop
ไลแคน|LYKN|2023|group|idol,t-pop
อ้ายฉีอี้|ATLAS Thailand|2021|group|idol,t-pop
เก็ตสึโนวา|Getsunova|2012|group|pop rock
ลิปตา|Lipta|2005|group|pop
ซีซันไฟฟ์|Season Five Thailand|2010|group|pop
มัสเกตเทียร์|Musketeers Thailand|2008|group|pop rock
ซิงกูลาร์|Singular Thailand|2010|group|pop
วันเดอร์เฟรม|Wonderframe|2017|person|hip hop,pop
ส้ม มารี|Zom Marie|2010|person|pop
"""

SEEDS=[]
for line in RAW.strip().splitlines():
    name,query,year,kind,tags=line.split("|",4)
    SEEDS.append({"name":name,"query":query,"begin_year":int(year),"type":kind,"tags":tags.split(",")})

def norm(v): return re.sub(r"[^a-z0-9ก-๙]","",unicodedata.normalize("NFKC",v).casefold())
def get(url):
    for n in range(4):
        p=subprocess.run(["curl","-fsS","--retry","3","--retry-all-errors","--connect-timeout","15","--max-time","90",url],capture_output=True,text=True)
        if p.returncode==0: return json.loads(p.stdout)
        if n==3: raise RuntimeError(p.stderr.strip())
        time.sleep(2**n)

def release_type(title):
    if re.search(r"\s[-–—]\s?Single$",title,re.I): return "single"
    if re.search(r"\s[-–—]\s?EP$",title,re.I): return "ep"
    return "album"

def fetch(seed):
    params={"term":seed["query"],"country":"TH","media":"music","entity":"musicArtist","limit":20}
    rows=get("https://itunes.apple.com/search?"+urllib.parse.urlencode(params)).get("results",[])
    wanted={norm(seed["query"]),norm(seed["query"]).replace("thailand",""),norm(seed["name"])}
    exact=[x for x in rows if norm(x.get("artistName","")).replace("thailand","") in wanted]
    if not exact and seed["name"] != seed["query"]:
        params={"term":seed["name"],"country":"TH","media":"music","entity":"musicArtist","limit":20}
        rows=get("https://itunes.apple.com/search?"+urllib.parse.urlencode(params)).get("results",[])
        exact=[x for x in rows if norm(x.get("artistName","")).replace("thailand","") in wanted]
    if not exact: return {**seed,"mbid":f"thai-manual-{norm(seed['name'])}","name_en":seed["query"],"area":"ประเทศไทย","albums":[],"songs":[]}
    artist=exact[0]; params={"id":artist["artistId"],"country":"TH","entity":"album","limit":200}
    rows=get("https://itunes.apple.com/lookup?"+urllib.parse.urlencode(params)).get("results",[])
    albums=[]; by_id={}
    for row in rows:
        cid=row.get("collectionId"); title=(row.get("collectionName") or "").strip()
        if not cid or not title or cid in by_id: continue
        art=(row.get("artworkUrl100") or "").replace("100x100bb","600x600bb")
        date=row.get("releaseDate",""); album={"title":title,"year":int(date[:4]) if date[:4].isdigit() else None,"release_type":release_type(title),"artwork":art or None,"apple_collection_id":cid,"tracks":[]}
        albums.append(album); by_id[cid]=album
    ids=list(by_id)
    for start in range(0,len(ids),20):
        batch=ids[start:start+20]; params={"id":",".join(map(str,batch)),"country":"TH","entity":"song"}
        for row in get("https://itunes.apple.com/lookup?"+urllib.parse.urlencode(params)).get("results",[]):
            cid=row.get("collectionId"); title=(row.get("trackName") or "").strip()
            if cid in by_id and row.get("wrapperType")=="track" and title and by_id[cid]["release_type"]!="single": by_id[cid]["tracks"].append({"title":title})
    albums.sort(key=lambda x:(x["year"] or 9999,x["title"])); songs=[]; seen=set()
    for album in albums:
        for track in album["tracks"]:
            key=track["title"].casefold()
            if key not in seen: seen.add(key); songs.append(track["title"])
    return {"mbid":f"thai-{artist['artistId']}","name":seed["name"],"name_en":artist.get("artistName") or seed["query"],"type":seed["type"],"begin_year":seed["begin_year"],"end_year":None,"area":"ประเทศไทย","tags":seed["tags"],"albums":albums,"songs":songs}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--empty",action="store_true"); parser.add_argument("--normalize",action="store_true"); args=parser.parse_args()
    existing=json.loads(OUT.read_text()) if (args.empty or args.normalize) and OUT.exists() else []
    by_name={a["name"]:a for a in existing}; targets=[] if args.normalize else [s for s in SEEDS if not args.empty or not by_name.get(s["name"],{}).get("albums")]
    out=[] if not (args.empty or args.normalize) else existing
    workers=2 if args.empty else 6
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(fetch,s):s for s in targets}
        for i,f in enumerate(as_completed(futures),1):
            seed=futures[f]
            try:
                item=f.result()
                if args.empty: out[out.index(by_name[seed["name"]])]=item
                else: out.append(item)
                print(f"[{i}/{len(targets)}] {seed['name']}: {len(item['albums'])}作品",flush=True)
            except Exception as e:
                print(f"失敗 {seed['name']}: {e}",flush=True)
                if not args.empty: out.append({**seed,"mbid":f"thai-manual-{i}","area":"ประเทศไทย","albums":[],"songs":[]})
            OUT.write_text(json.dumps(sorted(out,key=lambda x:(x["begin_year"],x["name"])),ensure_ascii=False,indent=2)+"\n")
    for i,item in enumerate(out,1):
        item.setdefault("mbid",f"thai-manual-{norm(item['name']) or i}")
        item.setdefault("name_en",item.get("query") or item["name"])
    out.sort(key=lambda x:(x["begin_year"],x["name"])); OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
    print(f"完了: {len(out)}組 / {sum(len(a['albums']) for a in out)}作品 / {sum(len(a['songs']) for a in out)}曲")
if __name__=="__main__": main()
