#!/usr/bin/env python3
"""場所の記録から items.json を書き出す。パーソナルデータベースの三大分類のひとつ。

行ったところ（ROWS）・また行きたいところ（PICKS）・行ってみたいところ（WANTS）の三レーン。
事実と評価を分けてあるのがこの形の肝で、行ったことは ROWS に一度だけ書き、
もう一度行きたい理由は PICKS に別で持つ。PICKS に載せた分だけ picks.html に出る。
「また行きたいところ」は一度行った上でのもう一度、「行ってみたいところ」はまだのところ。

旅についての考えそのものは note.html（旅のノート）にある。こちらは一覧の側。

★このファイルは公開リポジトリに入り、誰でも全文を読める。非公開という状態は
持たない方針なので、公開していいものだけを書く。住所や、どこに住んでいるかが
分かってしまう書き方はしない（「鳥の多い公園」のように、場所を特定しない呼び方にする）。
行った日も月までにして、日付までは書かない。

直し方は二通り。手元で直して python3 build_items.py を走らせるか、GitHub の編集画面で
このファイルだけを直してコミットするか。後者の場合は .github/workflows/build.yml が
代わりに走らせて items.json を作り直すので、手元のパソコンは要らない。どちらの場合も、
手元で続きを直すときは先に git pull しておく（向こうのコミットが増えているため）。
"""

import hashlib
import json
import re
from pathlib import Path

NOTE = ("場所・旅行（行ったところ・また行きたいところ・行ってみたいところ）。"
        "build_items.py が書き出す。直すのはあちら。")

# 行ったところ。区切りは | で、順番は
# slug | 題名 | 年 | 一行 | リンク | 元になった記録
# 年は行った年。分からないものは空にしておく（「時期不明」に入る）。
ROWS = """
mountain-climb|週末の登山|2026|||../musings/posts/p143.html
konpira|金毘羅宮|||https://www.google.com/maps?cid=1845215252137377470|
karasawa|涸沢カール|||https://www.google.com/maps?cid=8545746145143056529|
kamikochi|上高地|||https://www.google.com/maps?cid=11127904433132550151|
fukashima|深島|||https://www.google.com/maps?cid=8990188063075092287|
letao|ルタオ本店|||https://www.google.com/maps?cid=8259555981103032062|
oze|尾瀬ヶ原|||https://www.google.com/maps?cid=18374088831223961186|
imai-sakura|今井の桜|||https://www.google.com/maps?cid=9536023577075274811|
yamanohana|尾瀬 山の鼻小屋|||https://www.google.com/maps?cid=10467878208975739562|
bana|馬菜 銀座本店|||https://www.google.com/maps?cid=13668996851426507781|
imakin|お食事処 いまきん食堂|||https://www.google.com/maps?cid=15697323929618707803|
kabeyu|壁湯温泉 共同浴場|||https://www.google.com/maps?cid=3545928650347619119|
yufugawa|由布川峡谷|||https://www.google.com/maps?cid=9119419475049524356|
tomonaga|友永パン屋|||https://www.google.com/maps?cid=4605794428648913857|
suisaitei|水哉亭|||https://www.google.com/maps?cid=14777726099188977332|
himebotaru|ヒメボタルの見られる場所||||
daikanbo|大観峰|||https://www.google.com/maps?cid=15192827871379272824|
bogatsuru|坊ガツル|||https://www.google.com/maps?cid=16973300403295476258|
futagami|二上神社|||https://www.google.com/maps?cid=7838751254446397880|
tenan|そば処 天庵|||https://www.google.com/maps?cid=6259182303548972728|
hatozu|波当津海水浴場|||https://www.google.com/maps?cid=1708549664130368265|
shioyu|塩湯|||https://www.google.com/maps?cid=6225876405804632663|
matama|真玉海岸|||https://www.google.com/maps?cid=9837214995606711878|
mamedake|豆岳珈琲|||https://www.google.com/maps?cid=2146451082320436219|
gyosantei|魚山亭|||https://www.google.com/maps?cid=2466491443940294164|
ebisumaru|市場食堂 ゑびす丸|||https://www.google.com/maps?cid=10349574541747357311|
teshima|豊島美術館|||https://www.google.com/maps?cid=17591016499235052628|
okunoin|高野山 奥之院|||https://www.google.com/maps?cid=4604607727501443422|
british-villa|英国大使館別荘記念公園|||https://www.google.com/maps?cid=6052535047471249435|
nantai|日本料理 なんたい|||https://www.google.com/maps?cid=5436255483766288672|
zenjiro|たんや善治郎 仙台駅牛たん通り店|||https://www.google.com/maps?cid=17455946521057700427|
mikoda|盛岡神子田朝市|||https://www.google.com/maps?cid=14982991971668411330|
yukyu|悠久|||https://www.google.com/maps?cid=17394317688544276958|
shichibei|観音食堂 丼屋 七兵衛|||https://www.google.com/maps?cid=13698544910125792317|
shichifuku|七福温泉 宇戸の庄||閉業|https://www.google.com/maps?cid=17362073861751569408|
odawara-castle|小田原城|||https://www.google.com/maps?cid=8844996119651023042|
miyuki-beach|御幸の浜|||https://www.google.com/maps?cid=3029806558431406994|
rakujuen|楽寿園|||https://www.google.com/maps?cid=402143295366592709|
mizube-sanpo|水辺の散歩道|||https://www.google.com/maps?cid=8384635713723868785|
mishima-taisha|三嶋大社|||https://www.google.com/maps?cid=210925030818136168|
genbe-river|源兵衛川|||https://www.google.com/maps?cid=13404906076506982186|
kakitagawa|柿田川湧水群|||https://www.google.com/maps?cid=13114022169333299924|
sakuragawa|桜川|||https://www.google.com/maps?cid=17043833772032440775|
egawa-tei|江川邸|||https://www.google.com/maps?cid=12894937024761479195|
nirayama-furnace|韮山反射炉|||https://www.google.com/maps?cid=515233950563483598|
shuzenji|修禅寺|||https://www.google.com/maps?cid=12985407485604260770|
shuzenji-hie|修善寺 日枝神社|||https://www.google.com/maps?cid=7941516645903248844|
"""

# また行きたいところ。ここに載せた分だけ picks.html に出る。
# 文は self.json と前の items.json にあったものをそのまま移した。
PICKS = {
    "mountain-climb": "頂上に着いたとき、下山したあと、眠る前。大変だったからこそ、"
                      "そのあとの喜びが大きかった。登山の翌日、仕事が苦にならず頭がすっきりしていた。",
    # ここから下は Google マップの「また行きたい場所」リストから移した。
    # 理由はまだ書いていないので、ひとまず場所の種類を入れてある。
    "konpira": "神社",
    "karasawa": "景勝地",
    "kamikochi": "景勝地",
    "fukashima": "島",
    "letao": "洋菓子店",
    "oze": "自然保護公園",
    "imai-sakura": "観光名所",
    "yamanohana": "山小屋",
    "bana": "レストラン",
    "imakin": "和食店",
    "kabeyu": "日帰り温泉",
    "yufugawa": "景勝地",
    "tomonaga": "ベーカリー",
    "suisaitei": "魚料理店",
    "himebotaru": "ヒメボタル",
    "daikanbo": "山頂",
    "bogatsuru": "観光名所",
    "futagami": "神社",
    "tenan": "蕎麦店",
    "hatozu": "浜",
    "shioyu": "海鮮料理店",
    "matama": "景勝地",
    "mamedake": "カフェ・喫茶",
    "gyosantei": "海鮮料理店",
    "ebisumaru": "海鮮料理店",
    "teshima": "美術館",
    "okunoin": "仏教寺院",
    "british-villa": "記念公園",
    "nantai": "純和食店",
    "zenjiro": "牛タン店",
    "mikoda": "マーケット",
    "yukyu": "寿司店",
    "shichibei": "海鮮丼専門店",
}

# 行ってみたいところ。区切りは | で、順番は
# slug | 題名 | 一行 | メモ | 領域 | 細目 | 状態 | リンク | 元になった記録
# 領域は下の USES の領域名から選ぶ（違う語はビルドで止まる）。細目は自由語でよい。
# 状態に「いま」と書くと、want.html の先頭の節に入る。空なら「これから」。
WANTS = """
tsukuba|筑波山||自然の雄大さに、心から感動できる場所へ。|自然|山|||
overseas|海外の、心を動かされる場所||普段とはまったく違う景色に触れ、感動する体験をしたい。|遠くの国|海外|||
small-trip|行ったことのない街へ、小旅行||週末に別の場所に泊まる。いつもの散歩道を一本変えるくらいの小さな非日常から。|街と建築|小旅行|||../musings/posts/p072.html
historic-town|歴史ある街を歩き、建築や美術に出会う||古い建物や絵画を前に、それを作った人たちの思いや工夫に思いを馳せたい。|街と建築|歴史ある街|||../way-of-life/#pillars
mile-trip|マイルで飛行機に乗る旅||普段の支出から貯めたマイルで、飛行機に乗ってどこかへ。|遠くの国|飛行機|||../musings/posts/p057.html
"""

# 領域と細目。字下げの無い行が領域で 領域名|英字|アイコン|参照先、
# 字下げした行が細目で 細目名|slug,slug。同じものは一つの細目にだけ置く。
# 細目が一行も無い領域は、まだ行ったところが無いもの。
USES = """
自然|NATURE|tree|note.html#touch
  景勝地|kamikochi,yufugawa,daikanbo
  湿原|oze
  島と海|fukashima,hatozu,matama,miyuki-beach
  湧水と川|kakitagawa,genbe-river,mizube-sanpo,sakuragawa
  桜とホタル|imai-sakura,himebotaru
街と建築|TOWN|home|note.html#touch
  寺社|konpira,futagami,okunoin,mishima-taisha,shuzenji,shuzenji-hie
  城と史跡|odawara-castle,egawa-tei,nirayama-furnace
  建築と公園|british-villa,rakujuen
  市場|mikoda
美術と展示|ART|frame|note.html#touch
  美術館|teshima
温泉と宿|ONSEN|bath|
  温泉|kabeyu,shichifuku
  山小屋|yamanohana
キャンプと山|CAMP|tent|note.html#steps
  登山|mountain-climb
  山|karasawa,bogatsuru
食べもの|FOOD|meal|
  和食|bana,imakin,tenan,nantai,zenjiro
  海鮮|suisaitei,shioyu,gyosantei,ebisumaru,yukyu,shichibei
  パンと菓子と喫茶|letao,tomonaga,mamedake
遠くの国|ABROAD|globe|note.html#support
"""

# 都道府県。区切りは | で、順番は 都道府県 | slug,slug。index.html の「都道府県別」が読む。
# 都道府県名は下の PREF_NAMES の書き方に揃える（違う語はビルドで止まる）。並びは自由で、
# ページでは北から南へ（PREF_NAMES の順に）並べ直す。同じものは一つの県にだけ置く。
# ここに無い行ったところは「都道府県不明」にまとめて出る。座標を書かない場所
# （ヒメボタルなど）でも、県までなら場所の特定にはならないので書いてよい。
PREFS = """
北海道|letao
岩手県|mikoda
宮城県|zenjiro
茨城県|yukyu
栃木県|british-villa,nantai
群馬県|oze,yamanohana
千葉県|imai-sakura,shichibei
東京都|bana,suisaitei
神奈川県|odawara-castle,miyuki-beach
長野県|karasawa,kamikochi
静岡県|rakujuen,mizube-sanpo,mishima-taisha,genbe-river,kakitagawa,sakuragawa,egawa-tei,nirayama-furnace,shuzenji,shuzenji-hie
和歌山県|okunoin
鳥取県|gyosantei
香川県|konpira,teshima
愛媛県|ebisumaru
熊本県|imakin,daikanbo
大分県|fukashima,kabeyu,yufugawa,tomonaga,bogatsuru,hatozu,shioyu,matama,mamedake
宮崎県|futagami,tenan
"""

# 都道府県の正しい書き方と、ページでまとめる地方。北から南の順。
REGIONS = [
    ("北海道・東北", "HOKKAIDO & TOHOKU", "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県"),
    ("関東", "KANTO", "茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県"),
    ("中部", "CHUBU", "新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県"),
    ("近畿", "KINKI", "三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県"),
    ("中国", "CHUGOKU", "鳥取県 島根県 岡山県 広島県 山口県"),
    ("四国", "SHIKOKU", "徳島県 香川県 愛媛県 高知県"),
    ("九州・沖縄", "KYUSHU & OKINAWA", "福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県"),
]
PREF_NAMES = [p for _, _, ps in REGIONS for p in ps.split()]

# 地図に置くための座標。区切りは | で、順番は slug | 緯度 | 経度。
# picks.html の地図（map.js）が読む。ここに書いたものだけが点になる。
# ★家の近所の場所は書かない。点を置くと、どこに住んでいるかが分かってしまう。
# ヒメボタルの場所も、座標をそのまま公開することになるので書いていない。
COORDS = """
konpira|34.30926|133.82874
karasawa|36.29330|137.65893
kamikochi|36.24875|137.63806
fukashima|32.71904|131.92585
letao|43.19131|141.00743
oze|36.93417|139.23030
imai-sakura|35.83369|140.06468
yamanohana|36.91601|139.19767
bana|35.67186|139.76819
imakin|32.97497|131.03933
kabeyu|33.20491|131.16957
yufugawa|33.23528|131.45142
tomonaga|33.27459|131.50415
suisaitei|35.72112|139.19757
daikanbo|32.99637|131.06731
bogatsuru|33.10139|131.26083
futagami|32.68692|131.26746
tenan|32.70994|131.30704
hatozu|32.74924|131.87249
shioyu|33.03093|131.92073
matama|33.62267|131.47303
mamedake|33.38923|131.11486
gyosantei|35.53597|133.24632
ebisumaru|33.82773|132.71384
teshima|34.48970|134.09033
okunoin|34.22298|135.60572
british-villa|36.72660|139.48599
nantai|36.73958|139.50165
zenjiro|38.26107|140.88190
mikoda|39.68838|141.16242
yukyu|36.31247|140.58239
shichibei|35.73203|140.83890
"""

# 領域に入れないもの。いまは無い。
OUT = """
"""

# 領域に出していないものについての一行。出していないものが無ければ空。
LEFT = ""

ASSETS = ["style.css", "app.js", "map.js", "pref.js"]
PAGES = ["index.html", "picks.html", "want.html"]
SLUG = re.compile(r"^[a-z0-9-]+$")
YEAR = re.compile(r"^[12][0-9]{3}$")
# app.js が領域の外のものと「いま」の節に、pref.js が都道府県別に使うアイコン。どのページにも要る。
ALWAYS = ["star", "sparkle", "pin"]


def rows(block, cols):
    """| 区切りの表を読む。列の数が合わない行はその場で止める。"""
    out = []
    for n, line in enumerate(block.strip().splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != len(cols):
            raise SystemExit(f"{n}行目の列が{len(parts)}個（{len(cols)}個のはず）: {line}")
        out.append(dict(zip(cols, parts)))
    return out


def check_common(it, where):
    """slug・年・リンクの書き方を確かめる。どれも直せば通る形の間違い。"""
    if not SLUG.match(it["slug"]):
        raise SystemExit(f"{where} の slug は英小文字・数字・ハイフンだけ: {it['slug']}")
    if it.get("year") and not YEAR.match(it["year"]):
        raise SystemExit(f"{where} の年は4桁: {it['slug']} の {it['year']}")
    if it.get("url") and not it["url"].startswith(("http://", "https://")):
        raise SystemExit(f"{where} のリンクは http/https だけ: {it['slug']}")
    if it.get("source") and not it["source"].startswith(("./", "../")):
        raise SystemExit(f"{where} の元になった記録は相対パスで: {it['slug']} の {it['source']}")


def check_icons(here, names):
    """使うアイコンが三枚ぜんぶに埋まっているか確かめる。

    優待で一度やられている。want.html にアイコンを三つしか持たせないまま銘柄を足して、
    カードの丸が空のまま公開された。線画は各HTMLに埋め込む作りなので、
    一枚だけ足し忘れても他の二枚では正しく出てしまい、見落としやすい。
    """
    for page in PAGES:
        have = set(re.findall(r'<symbol id="ic-([a-z0-9-]+)"', (here / page).read_text(encoding="utf-8")))
        missing = sorted(set(names) - have)
        if missing:
            raise SystemExit(f"{page} にアイコンが埋まっていない: {missing}")


def stamp_assets(here):
    """style.css と app.js の URL に中身のハッシュを付ける。

    一度来た人のブラウザには前の app.js が残っている。ページとデータだけ新しくなると
    古いコードが新しい形の items.json を読むことになり、節がまるごと出なくなる。
    中身が変わればURLも変わるようにして、取り違えが起きないようにする。
    """
    tag = hashlib.sha256(b"".join((here / f).read_bytes() for f in ASSETS)).hexdigest()[:8]
    touched = []
    for page in here.glob("*.html"):
        t = u = page.read_text(encoding="utf-8")
        for f in ASSETS:
            u = re.sub(rf'({re.escape(f)})(\?v=[0-9a-f]+)?"', rf'\1?v={tag}"', u)
        if u != t:
            page.write_text(u, encoding="utf-8")
            touched.append(page.name)
    return f"共通ファイルの版を {tag} にした" + (f"（{'・'.join(touched)}）" if touched else "（変更なし）")


def main():
    items = rows(ROWS, ["slug", "title", "year", "note", "url", "source"])
    wants = rows(WANTS, ["slug", "title", "note", "memo", "use", "sub", "state", "url", "source"])

    for it in items:
        check_common(it, "ROWS")
    for w in wants:
        check_common(w, "WANTS")

    slugs = [i["slug"] for i in items] + [w["slug"] for w in wants]
    dup = sorted({s for s in slugs if slugs.count(s) > 1})
    if dup:
        raise SystemExit(f"slug が重なっている: {dup}")

    by_slug = {i["slug"]: i for i in items}
    unknown = sorted(set(PICKS) - set(by_slug))
    if unknown:
        raise SystemExit(f"PICKS に ROWS に無い slug がある: {unknown}")
    for slug, memo in PICKS.items():
        by_slug[slug]["memo"] = memo

    # 領域と細目。字下げの無い行が領域、字下げした行が細目。
    uses, seen = [], []
    for line in USES.strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  "):
            if not uses:
                raise SystemExit(f"領域より先に細目が来ている: {line.strip()}")
            sub, codes = line.strip().split("|")
            codes = [c.strip() for c in codes.split(",") if c.strip()]
            uses[-1]["subs"].append(sub)
            uses[-1]["n"] += len(codes)
            seen += codes
            for c in codes:
                if c in by_slug:
                    by_slug[c]["use"], by_slug[c]["sub"] = uses[-1]["name"], sub
        else:
            name, en, ic, ref = line.split("|")
            uses.append({"name": name, "en": en, "icon": ic, "ref": ref, "subs": [], "n": 0})

    dup = sorted({c for c in seen if seen.count(c) > 1})
    if dup:
        raise SystemExit(f"USES で二つの細目に置かれた slug がある: {dup}")

    ghost = sorted(c for c in seen if c not in by_slug)
    if ghost:
        raise SystemExit(f"USES に ROWS に無い slug がある: {ghost}")

    out_slugs = [c.strip() for c in OUT.replace("\n", "").split(",") if c.strip()]
    stray = sorted(c for c in out_slugs if c not in by_slug)
    if stray:
        raise SystemExit(f"OUT に ROWS に無い slug がある: {stray}")

    # 行を足したときの入れ忘れを防ぐ。どこかの領域に置くか、出さないと決めるか。
    nowhere = sorted(c for c in by_slug if c not in seen and c not in out_slugs)
    if nowhere:
        raise SystemExit(f"USES にも OUT にも無い slug がある: {nowhere}")

    names = {u["name"] for u in uses}
    bad = sorted({w["use"] for w in wants if w["use"] and w["use"] not in names})
    if bad:
        raise SystemExit(f"WANTS の領域が領域名に無い: {bad}")
    bad = sorted({w["state"] for w in wants if w["state"] not in ("", "いま")})
    if bad:
        raise SystemExit(f"WANTS の状態は空か「いま」だけ: {bad}")

    here = Path(__file__).resolve().parent
    check_icons(here, [u["icon"] for u in uses] + ALWAYS)

    # 都道府県。PREF_NAMES に無い書き方や、ROWS に無い slug、二つの県に置いた slug はここで止める。
    pref_seen = []
    for p in rows(PREFS, ["pref", "slugs"]):
        if p["pref"] not in PREF_NAMES:
            raise SystemExit(f"PREFS の都道府県名が違う（「県」「府」「都」まで書く）: {p['pref']}")
        for c in [c.strip() for c in p["slugs"].split(",") if c.strip()]:
            if c not in by_slug:
                raise SystemExit(f"PREFS に ROWS に無い slug がある: {c}")
            if c in pref_seen:
                raise SystemExit(f"PREFS で二つの県に置かれた slug がある: {c}")
            pref_seen.append(c)
            by_slug[c]["pref"] = p["pref"]
    regions = [{"name": n, "en": en, "prefs": ps.split()} for n, en, ps in REGIONS]

    # 地図の座標。ROWS に無い slug や、日本の外に出る値はここで止める。
    for c in rows(COORDS, ["slug", "lat", "lng"]):
        if c["slug"] not in by_slug:
            raise SystemExit(f"COORDS に ROWS に無い slug がある: {c['slug']}")
        lat, lng = float(c["lat"]), float(c["lng"])
        if not (20 <= lat <= 46 and 122 <= lng <= 154):
            raise SystemExit(f"COORDS の座標が日本の外: {c['slug']}")
        by_slug[c["slug"]]["lat"], by_slug[c["slug"]]["lng"] = lat, lng

    # 写真は images/<slug>.jpg に置いてあれば拾う。items.json は生成物なので、
    # 写真があるかどうかはファイルの側で決める（誰も items.json に書き戻さない）。
    for it in items + wants:
        if (here / "images" / (it["slug"] + ".jpg")).exists():
            it["img"] = f"images/{it['slug']}.jpg"

    data = {
        "note": NOTE,
        "items": [{k: v for k, v in i.items() if v} for i in items],
        "wants": [{k: v for k, v in w.items() if v} for w in wants],
        "uses": uses,
        "regions": regions,
        "left": LEFT,
    }
    (here / "items.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"items.json を書いた（{len(items)}件・お気に入り{len(PICKS)}件・これから{len(wants)}件）")
    print(stamp_assets(here))


if __name__ == "__main__":
    main()
