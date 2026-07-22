# CS50x — Harvard University

**CS50's Introduction to Computer Science** の課題・演習をまとめたリポジトリです。
Harvard University が提供するオンライン講座 [CS50x](https://cs50.harvard.edu/x/) で取り組んだ
Problem Set（問題集）と最終プロジェクトを収録しています。

CS50x では、C 言語から始めて Python・SQL・Web 開発へと進み、コンピュータサイエンスの
基礎（アルゴリズム、データ構造、メモリ、リソース管理、Web プログラミングなど）を学びます。

## 収録内容

学習の流れ（週）ごとに整理しています。

### Week 1 — C
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [me/](me/), [world/](world/) | Hello, World | C |
| [mario-more/](mario-more/) | Mario（ピラミッド描画） | C |
| [credit/](credit/) | クレジットカード番号の検証 | C |

### Week 2 — Arrays
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [scrabble/](scrabble/) | Scrabble（得点計算） | C |
| [readability/](readability/) | Readability（可読性指標） | C |
| [caesar/](caesar/) | Caesar 暗号 | C |

### Week 3 — Algorithms
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [sort/](sort/) | ソートアルゴリズムの分析 | — |
| [plurality/](plurality/) | Plurality（多数決選挙） | C |
| [runoff/](runoff/) | Runoff（決選投票） | C |

### Week 4 — Memory
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [volume/](volume/) | Volume（音量調整） | C |
| [filter-less/](filter-less/) | Filter（画像フィルタ） | C |
| [recover/](recover/) | Recover（JPEG 復元） | C |

### Week 5 — Data Structures
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [inheritance/](inheritance/) | Inheritance（血液型シミュレーション） | C |
| [speller/](speller/) | Speller（ハッシュテーブルによるスペルチェッカ） | C |

### Week 6 — Python
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [sentimental-hello/](sentimental-hello/) | Hello | Python |
| [sentimental-mario-more/](sentimental-mario-more/) | Mario | Python |
| [sentimental-credit/](sentimental-credit/) | Credit / Readability | Python |
| [dna/](dna/) | DNA（プロファイルの照合） | Python |

### Week 7 — SQL
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [songs/](songs/) | Songs（クエリ演習） | SQL |
| [movies/](movies/) | Movies（クエリ演習） | SQL |
| [fiftyville/](fiftyville/) | Fiftyville（SQL ミステリー） | SQL |

### Week 8 — HTML, CSS, JavaScript
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [trivia/](trivia/) | Trivia（クイズページ） | HTML / CSS / JS |
| [homepage/](homepage/) | Homepage（自作ホームページ） | HTML / CSS / JS |

### Week 9 — Flask
| ディレクトリ | 課題 | 言語 |
|---|---|---|
| [birthdays/](birthdays/) | Birthdays（誕生日管理） | Python / Flask |
| [finance/](finance/) | Finance（株取引シミュレーション） | Python / Flask |

### Final Project
| ディレクトリ | 内容 | 言語 |
|---|---|---|
| [final-project/](final-project/) | **DevLog** — 学習記録を管理する Web アプリ | Python / Flask / SQLite |

**DevLog** は、日々のプログラミング学習を記録・管理できる Web アプリケーションです。
ユーザー登録・ログイン、学習記録の追加/編集/削除、カテゴリによる絞り込み、学習時間の集計、
目標管理などの機能を持ちます。詳細は [final-project/README.md](final-project/README.md) を参照してください。

- デモ動画: https://youtu.be/L51_xgp1o9w

## 使用技術

- **C** — Week 1〜5 の課題
- **Python** — Week 6 以降の課題、Flask アプリ
- **SQL (SQLite)** — Week 7 のクエリ、Web アプリのデータ保存
- **HTML / CSS / JavaScript / Bootstrap** — Web フロントエンド
- **Flask / Jinja** — Web アプリケーションフレームワーク

## ビルドと実行

### C の課題
CS50 の学習環境では、付属の `make` で個別にビルドできます。

```sh
cd mario-more
make mario
./mario
```

### Python の課題

```sh
cd dna
python dna.py databases/large.csv sequences/5.txt
```

### Flask アプリ（finance / birthdays / final-project）

```sh
cd final-project
pip install -r requirements.txt
flask run
```

## ライセンスと注意

このリポジトリは学習目的の個人的な提出物です。
CS50 には [Academic Honesty](https://cs50.harvard.edu/x/honesty/) ポリシーがあります。
これから同じ課題に取り組む方は、解答をそのまま写すのではなく、自分で考える参考程度にとどめてください。
