import { loadData, decadeOf } from "../data.js"; import { artistCardHtml } from "../components/artist-card.js";
const DECADES=[
{year:1930,label:"1930〜40年代",desc:"バンコクの楽団、映画、ラジオを通じて西洋式の編曲とタイ語の歌が結びつき、プレーン・タイ・サーコンが成立。スントラーポーンは近代タイの大衆歌謡を支える洗練された語法を築いた。"},
{year:1950,label:"1950年代",desc:"地方出身者の暮らし、恋、郷愁を歌うルークトゥンが輪郭を現す。スラポン・ソムバッチャルーンらの録音は、農村の言葉と都市のレコード産業を結びつけた。"},
{year:1960,label:"1960年代",desc:"テレビと電気楽器が普及し、ルークトゥンとモーラムが大衆舞台で発展。バンコクでは洋楽を演奏するストリング・コンボが生まれ、The Impossiblesなどがタイ語ポップの可能性を広げた。"},
{year:1970,label:"1970年代",desc:"民主化運動と社会の緊張のなか、Caravanらのプレーン・プア・チーウィットが生活と政治を歌った。一方で都会的なストリング、ディスコ、ファンクがテレビとナイトクラブを彩った。"},
{year:1980,label:"1980年代",desc:"カラバオが社会派ロックを巨大な大衆音楽へ押し広げ、GMM Grammyなどの音楽企業が成長。プムプアン・ドゥアンチャンは電子的な編曲でルークトゥンを現代化した。"},
{year:1990,label:"1990年代",desc:"Bird Thongchaiらのポップ、Losoのロック、Joey Boyのラップが大規模市場で共存。Bakery MusicとModerndogはオルタナティブ／インディーの新しい聴衆を育てた。"},
{year:2000,label:"2000年代",desc:"Bodyslam、Big Ass、Silly Foolsなどのバンドがフェスとチャートを牽引。ルークトゥンとモーラムもVCDや地方興行を通じて拡大し、ポップとの境界がさらに流動化した。"},
{year:2010,label:"2010年代",desc:"YouTubeとストリーミングが流通を変え、Phum Viphurit、Polycat、MILLIらが国外にも届く。BNK48の成功はアイドル型ファンダムを定着させ、T-POPという呼称が再び強く意識された。"},
{year:2020,label:"2020年代〜",desc:"4EVE、PiXXiE、BUSなどのグループと、Billkin、PP Krit、Jeff Saturらの映像文化が結びつき、T-POPは東南アジア規模へ展開。地方語、ヒップホップ、伝統音楽も同じ配信空間で交差する。"}];
export async function renderTimeline(view){view.innerHTML='<div class="loading">読み込み中…</div>';const{artists}=await loadData();const by=new Map(DECADES.map(d=>[d.year,[]]));artists.forEach(a=>{let dec=decadeOf(a.begin_year);if(dec<1930)dec=1930;if(dec>2020)dec=2020;if(by.has(dec))by.get(dec).push(a);});view.innerHTML=`<section class="hero"><p class="eyebrow">A STORY OF THAI POPULAR MUSIC</p><h1 class="page-title">タイのポップミュージックを<br>時代と地域からたどる。</h1><p class="page-lead">ルークトゥン、モーラム、人生のための歌、ロック、インディー、T-POPまで。${artists.length}組の入り口から多層的なタイ音楽史を見渡せます。</p></section>${DECADES.map(d=>{const list=by.get(d.year).sort((a,b)=>a.begin_year-b.begin_year||a.name.localeCompare(b.name,"th"));return `<section class="decade-block"><div class="decade-header"><span class="decade-year">${d.label}</span><span class="chip">${list.length}組</span></div><p class="decade-desc">${d.desc}</p><div class="artist-grid">${list.map(artistCardHtml).join("")}</div></section>`;}).join("")}`;}
