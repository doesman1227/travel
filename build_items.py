#!/usr/bin/env python3
"""場所の記録から items.json を書き出す。パーソナルデータベースの三大分類のひとつ。

行ったところ（rows）・また行きたいところ（picks）・行ってみたいところ（wants）の三レーン。
事実と評価を分けてあるのがこの形の肝で、行ったことは rows に一度だけ書き、
もう一度行きたい理由は picks に別で持つ。picks に載せた分だけ picks.html に出る。
「また行きたいところ」は一度行った上でのもう一度、「行ってみたいところ」はまだのところ。

旅についての考えそのものは note.html（旅のノート）にある。こちらは一覧の側。

★このファイルは公開リポジトリに入り、誰でも全文を読める。非公開という状態は
持たない方針なので、公開していいものだけを書く。住所や、どこに住んでいるかが
分かってしまう書き方はしない（「鳥の多い公園」のように、場所を特定しない呼び方にする）。
行った日も月までにして、日付までは書かない。


データは data.json にあり、このファイルは読んで確かめて items.json を書くだけ。
直し方は三通り。Mac の管理パネル（http://localhost:8787/db/travel/）から直すか、
data.json を手で直して python3 build_items.py を走らせるか、GitHub の編集画面で
data.json を直してコミットするか（.github/workflows/build.yml が代わりにビルドする）。
どの場合も、手元で続きを直すときは先に git pull しておく（向こうのコミットが増えているため）。

data.json のキー:
- rows    行ったところ。{slug, title, year, note, url, source, memo}。空の欄は書かない。
          memo は、また行きたい印の無い行のメモ（ページには出ない）。
          年は行った年。分からないものは空にしておく。
- picks   また行きたいところ。{slug: メモ}。ここに載せた分だけ picks.html に出る。メモは空でもよい。
- wants   行ってみたいところ。{slug, title, note, memo, use, sub, state, url, source}。
          use は uses の領域名から。state に「いま」と書くと want.html の先頭の節に入る。
- others  どのチェックも付いていない場所。wants と同じ欄に year を足したもの。ページには出ない。
- uses    領域と細目。[{name, en, icon, ref, subs: [{name, slugs}]}]。同じ slug は一つの細目にだけ。
          細目が一つも無い領域は、まだ行ったところが無いもの。
- out     領域に入れない slug。
- left    領域に出していないものについての一行。
- prefs   都道府県。[{pref, slugs}]。pref は PREF_NAMES の綴り（「県」「府」「都」まで）。
          並びは自由で、ページでは北から南へ並べ直す。同じ slug は一つの県にだけ。
          ここに無い行ったところは「都道府県不明」にまとめて出る。座標を書かない場所
          （ヒメボタルなど）でも、県までなら場所の特定にはならないので書いてよい。
- coords  地図の座標。[{slug, lat, lng}]。picks.html の地図（map.js）が読み、書いたものだけが点になる。
          ★家の近所の場所は書かない。点を置くと、どこに住んでいるかが分かってしまう。
          ヒメボタルの場所も、座標をそのまま公開することになるので書いていない。
"""

import hashlib
import json
import re
from pathlib import Path

NOTE = ("場所・旅行（行ったところ・また行きたいところ・行ってみたいところ）。"
        "build_items.py が書き出す。直すのはあちら。")

ROW_KEYS = ["slug", "title", "year", "note", "url", "source"]
WANT_KEYS = ["slug", "title", "note", "memo", "use", "sub", "state", "url", "source"]
# 行ったところだけが持てる欄。また行きたい印を付けていないときのメモの置き場（ページには出ない）。
ROW_EXTRA = ["memo"]
# どのチェックも付いていない場所。データには残すが、ページには出さない。
OTHER_KEYS = ["slug", "title", "year", "note", "memo", "use", "sub", "state", "url", "source"]
DATA_KEYS = ["rows", "picks", "wants", "others", "uses", "out", "left", "prefs", "coords"]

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

ASSETS = ["style.css", "app.js", "map.js", "pref.js"]
PAGES = ["index.html", "picks.html", "want.html"]
SLUG = re.compile(r"^[a-z0-9-]+$")
YEAR = re.compile(r"^[12][0-9]{3}$")
# app.js が領域の外のものと「いま」の節に、pref.js が都道府県別に使うアイコン。どのページにも要る。
ALWAYS = ["star", "sparkle", "pin"]


class DataError(Exception):
    """直せば通る形の間違い。コマンドでは SystemExit に、パネルでは画面の言葉になる。"""


def fail(msg):
    raise DataError(msg)


def table(data, key, cols, allowed=()):
    """data[key] の各件を、cols の順に全部の欄をそろえた辞書にする。知らない欄は止める。

    allowed は書いてあってもよいが items.json には出さない欄。
    """
    out = []
    for n, r in enumerate(data[key], 1):
        if not isinstance(r, dict):
            fail(f"{key} の{n}件目が {{…}} の形になっていない")
        extra = sorted(set(r) - set(cols) - set(allowed))
        if extra:
            fail(f"{key} の{n}件目に知らない欄がある: {extra}")
        out.append({c: str(r.get(c, "")).strip() for c in cols})
    return out


def load(here):
    data = json.loads((here / "data.json").read_text(encoding="utf-8"))
    data.setdefault("others", [])  # 2026-12-16 に足したキー。無い data.json も読めるように。
    for k in DATA_KEYS:
        if k not in data:
            fail(f"data.json に {k} が無い")
    return data


def dump_data(data):
    """1項目1行で書く。GitHub の差分が 1件 = 1行になるように。"""
    j = lambda v: json.dumps(v, ensure_ascii=False)
    parts = []
    for k in DATA_KEYS:
        v = data[k]
        if isinstance(v, list) and v:
            body = ",\n".join("    " + j(x) for x in v)
            parts.append(f"  {j(k)}: [\n{body}\n  ]")
        elif isinstance(v, dict) and v:
            body = ",\n".join(f"    {j(a)}: {j(b)}" for a, b in v.items())
            parts.append(f"  {j(k)}: {{\n{body}\n  }}")
        else:
            parts.append(f"  {j(k)}: {j(v)}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def check_common(it, where):
    """slug・年・リンクの書き方を確かめる。どれも直せば通る形の間違い。"""
    if not SLUG.match(it["slug"]):
        raise DataError(f"{where} の slug は英小文字・数字・ハイフンだけ: {it['slug']}")
    if it.get("year") and not YEAR.match(it["year"]):
        raise DataError(f"{where} の年は4桁: {it['slug']} の {it['year']}")
    if it.get("url") and not it["url"].startswith(("http://", "https://")):
        raise DataError(f"{where} のリンクは http/https だけ: {it['slug']}")
    if it.get("source") and not it["source"].startswith(("./", "../")):
        raise DataError(f"{where} の元になった記録は相対パスで: {it['slug']} の {it['source']}")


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
            raise DataError(f"{page} にアイコンが埋まっていない: {missing}")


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

def build_payload(data, here):
    """items.json の中身を作る。書き込みはしない。不正なら DataError。"""
    items = table(data, "rows", ROW_KEYS, ROW_EXTRA)
    wants = table(data, "wants", WANT_KEYS)
    others = table(data, "others", OTHER_KEYS)

    for it in items:
        check_common(it, "ROWS")
    for w in wants:
        check_common(w, "WANTS")
    for o in others:
        check_common(o, "OTHERS")

    slugs = [i["slug"] for i in items] + [w["slug"] for w in wants] + [o["slug"] for o in others]
    dup = sorted({s for s in slugs if slugs.count(s) > 1})
    if dup:
        fail(f"slug が重なっている: {dup}")

    by_slug = {i["slug"]: i for i in items}
    picks = data["picks"]
    unknown = sorted(set(picks) - set(by_slug))
    if unknown:
        fail(f"PICKS に ROWS に無い slug がある: {unknown}")
    # また行きたい印。理由（メモ）は空でもよい。印があれば picks.html に出る。
    for slug, memo in picks.items():
        if str(memo).strip():
            by_slug[slug]["memo"] = str(memo).strip()
        by_slug[slug]["again"] = True

    # 領域と細目。
    uses, seen = [], []
    for u in data["uses"]:
        if not u.get("name"):
            fail("名前の無い領域がある")
        uses.append({"name": u["name"], "en": u.get("en", ""), "icon": u.get("icon", ""),
                     "ref": u.get("ref", ""), "subs": [], "n": 0})
        for s in u.get("subs", []):
            codes = [c.strip() for c in s.get("slugs", []) if c.strip()]
            uses[-1]["subs"].append(s["name"])
            uses[-1]["n"] += len(codes)
            seen += codes
            for c in codes:
                if c in by_slug:
                    by_slug[c]["use"], by_slug[c]["sub"] = u["name"], s["name"]

    dup = sorted({c for c in seen if seen.count(c) > 1})
    if dup:
        fail(f"USES で二つの細目に置かれた slug がある: {dup}")

    ghost = sorted(c for c in seen if c not in by_slug)
    if ghost:
        fail(f"USES に ROWS に無い slug がある: {ghost}")

    out_slugs = [c.strip() for c in data["out"] if c.strip()]
    stray = sorted(c for c in out_slugs if c not in by_slug)
    if stray:
        fail(f"OUT に ROWS に無い slug がある: {stray}")

    # 行を足したときの入れ忘れを防ぐ。どこかの領域に置くか、出さないと決めるか。
    nowhere = sorted(c for c in by_slug if c not in seen and c not in out_slugs)
    if nowhere:
        fail(f"USES にも OUT にも無い slug がある: {nowhere}")

    names = {u["name"] for u in uses}
    bad = sorted({w["use"] for w in wants + others if w["use"] and w["use"] not in names})
    if bad:
        fail(f"WANTS の領域が領域名に無い: {bad}")
    bad = sorted({w["state"] for w in wants + others if w["state"] not in ("", "いま")})
    if bad:
        fail(f"WANTS の状態は空か「いま」だけ: {bad}")

    check_icons(here, [u["icon"] for u in uses] + ALWAYS)

    # 都道府県と座標は、行ったところ・行ってみたいところ・どれも無しのどれにも付けられる
    # （チェックを付け替えても失われないように）。ページに出るのは行ったところの分だけ。
    any_slug = dict(by_slug, **{w["slug"]: w for w in wants}, **{o["slug"]: o for o in others})

    # 都道府県。PREF_NAMES に無い書き方や、どこにも無い slug、二つの県に置いた slug はここで止める。
    pref_seen = []
    for p in data["prefs"]:
        if p["pref"] not in PREF_NAMES:
            fail(f"PREFS の都道府県名が違う（「県」「府」「都」まで書く）: {p['pref']}")
        for c in [c.strip() for c in p["slugs"] if c.strip()]:
            if c not in any_slug:
                fail(f"PREFS に ROWS に無い slug がある: {c}")
            if c in pref_seen:
                fail(f"PREFS で二つの県に置かれた slug がある: {c}")
            pref_seen.append(c)
            any_slug[c]["pref"] = p["pref"]
    regions = [{"name": n, "en": en, "prefs": ps.split()} for n, en, ps in REGIONS]

    # 地図の座標。ROWS に無い slug や、日本の外に出る値はここで止める。
    for c in data["coords"]:
        if c["slug"] not in any_slug:
            fail(f"COORDS に ROWS に無い slug がある: {c['slug']}")
        lat, lng = float(c["lat"]), float(c["lng"])
        if not (20 <= lat <= 46 and 122 <= lng <= 154):
            fail(f"COORDS の座標が日本の外: {c['slug']}")
        any_slug[c["slug"]]["lat"], any_slug[c["slug"]]["lng"] = lat, lng

    # 写真は images/<slug>.jpg に置いてあれば拾う。items.json は生成物なので、
    # 写真があるかどうかはファイルの側で決める（誰も items.json に書き戻さない）。
    for it in items + wants:
        if (here / "images" / (it["slug"] + ".jpg")).exists():
            it["img"] = f"images/{it['slug']}.jpg"

    return {
        "note": NOTE,
        "items": [{k: v for k, v in i.items() if v} for i in items],
        "wants": [{k: v for k, v in w.items() if v} for w in wants],
        "uses": uses,
        "regions": regions,
        "left": data["left"],
    }


def validate(data, here):
    """パネルが保存の前に呼ぶ。空なら通った。"""
    try:
        build_payload(data, here)
    except DataError as e:
        return [str(e)]
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        return [f"data.json の形が違う: {e!r}"]
    return []


def main():
    here = Path(__file__).resolve().parent
    try:
        data = load(here)
        payload = build_payload(data, here)
    except DataError as e:
        raise SystemExit(str(e))
    (here / "items.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"items.json を書いた（{len(payload['items'])}件・お気に入り{len(data['picks'])}件・"
          f"これから{len(payload['wants'])}件）")
    print(stamp_assets(here))


if __name__ == "__main__":
    main()
