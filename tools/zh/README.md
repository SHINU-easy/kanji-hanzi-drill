# 簡体字の筆順データ（data/zh/）の作り方

2026-12-25、上野振宇（共同作成：Claude）。

1. 作業フォルダーに次を置く。
   - `animCJK/graphicsZhHans.txt`（https://github.com/parsimonhi/animCJK 、字形は Arphic Public License）
   - `x_hanzi-writer-data-2.0.1/`（npm の hanzi-writer-data 2.0.1、Arphic Public License）
   - `cjkvi-ids/ids.txt`（https://github.com/cjkvi/cjkvi-ids 。字の組み立てを調べるためだけに使い、データには入れない）
   - 図鑑の `data/zukan.json`（GF 0023-2020 の笔顺・拼音・繁体字・日本の字）と、語彙一覧の `words.json`
2. `python3 compose.py`：ない字を、ほかの字の部品から組み立てる（909字）→ `composed.json`
3. `python3 manual.py`：自動で作れない字を、部品の置き方を決めて作る → `manual.json`
4. `python3 final.py`：全8105字をまとめ、画の種類（横竖撇点折）を GF 0023-2020 と照合する → `final.json`
5. `python3 build_zh.py ../../data/zh`：アプリ用に書き出す
6. `python3 tests/test_hans.py`

- 画の順の直しは `perms.py` に書く（値は、新しい順に並べたもとの画の番号）。
- 照合で残る「種類が合わない画」は、竖钩・短い点などの見分けの誤差で、図（`/tmp/fb.png`）で確かめた。

## 繁体字（台湾の標準、data/tw/）

1. 上の作業フォルダーに、さらに `animCJK/graphicsZhHant.txt`、`zsd/`（https://github.com/g0v/zh-stroke-data ）、`mdd/dict-revised.json`（https://github.com/g0v/moedict-data ）、Unihan の `kMandarin.txt` を置く。zsd と mdd は照合と読みの確認だけに使い、字形はアプリに入れない。
2. `python3 tw.py`：字形の候補を、教育部の画の位置と対応づける（順番・向き）→ `tw_match.json`
3. `python3 twcomp.py`：形が合わない字・ない字を、合っている字の部品から組み立てる → `tw_fin.json`
4. `python3 twpass3.py 0`・`python3 twpass3.py 1`：粗い字を、部品の伸び縮みを許して作り直す。`python3 twpass3.py 9 字…`：指定した字だけ
5. `python3 twpick.py`：良いほうを選ぶ → `tw_fin2.json`。`python3 twfinal.py` → `tw_final.json`（全字の順番を照合）
6. `python3 build_tw.py ../../data/tw` → `python3 build_zh.py ../../data/zh`（この順。大陸と台湾のちがいの印を簡体字にも入れるため）
7. `python3 tests/test_hant.py`・`python3 tests/test_hans.py`

- zsd には、同じ画が二重に入った字が12字あった（回・寓・寞・年・慰・懂・榻・瞞・薄・藐・蝨・製）。`moe.py` の `DROP` で取り除く。
