<!-- markdownlint-disable MD033-->
# ディスプレイ製造装置のタクト／サイクルタイム最適化：取り組み事例調査

- 調査日: 2026-12-12
- 調査範囲: 作業環境のファイアウォール許可ドメイン（`DOMAINS.md`）内で到達できた情報源
- 収録: 表 146 行（文献・資料 199 件）＋業界・ベンダー情報。機械抽出した未精査の候補一覧は `candidates.csv` にあります

---

## 0. 要約

1. **タクト短縮の取り組みは4つの階層に分かれる**。(L1) 装置内のモーション・機構（ロボット、ステージ、搬送）、(L2) 装置内の動作順序・スケジューリング（クラスタツール、インライン装置、バッファ）、(L3) ベイ・ライン間搬送（AMHS、ストッカ、AGV）、(L4) 工程・FAB全体の投入、ディスパッチ、WIP制御、の4つ。文献の量は L2（クラスタツール理論）と L4（TFT-LCDのスケジューリング）が最も多い。
2. **装置レベルで効く打ち手**は大きく5つ。①停止後の**振動整定待ち**をなくす（制振制御、軌道計画、構造剛性）、②**同時入替え（スワップ）**（ダブルアーム、デュアルグリッパ）、③**並列化**（マルチヘッド、冗長チャンバ）、④**非処理時間の短縮**（ロードロックの排気・ベント、アライメント）、⑤**プロセス方式そのものの高速化**（蒸着源、ODF、乾燥）。
3. 数値付きの代表例:
   - 第10世代ガラス基板の搬送ロボットで、同時入替えを含むパターンの**タクト37.4秒**（安川電機、2007年、原文確認済）
   - 10.5G WOLED用リニアノズル源で**タクト70秒**・膜厚均一性±1%（SID 2025）
   - ベルト蒸発源インライン装置で**1分TACT**（JSID 2008）
   - エアナイフ形状の最適化で乾燥効率**約30%向上**（搬送速度の制約を緩和）
   - FPDストッカ台車への制振制御で**2.6秒短縮**（オムロン。検索要約のみで原文未確認）
4. **インライン装置特有の論点**として、タクトを詰めるほど基板同士の「衝突（待ち）」確率が上がる。処理時間のばらつきからこの確率を閉形式で求め、バッファ数を最小化する研究がある（千葉ら、日本）。
5. **FAB・工程レベル**では、ボトルネック（フォトリソ）を最適化手法で、非ボトルネックをディスパッチ則で扱う階層的な構成が定番。投入・WIP制御（CONWIP、リーン・プル、シミュレーションに基づく投入）でサイクルタイムやアイドルを大きく減らした事例がある（平均CT 15.4日→4.82日、WIP −34.57%、CF FABのアイドル −60%超）。
6. **最近（2023–2026年）は学習型が増えている**: 深層強化学習（搬送ロボットのガラス流量制御、フォトリソ、OLED蒸着・封止、ストッカ）、デジタルツインと強化学習による投入順序の最適化、など。
7. **本リポジトリの「Eログ」（時刻・ユニット・ポジション・イベント）に最も近い先行例**は、装置イベントログからタクトロスを分解する一連の研究。具体例は、イベントベースのリソ生産性分析（SPIE 2000/2003）、ウェハ単位OEE（ASMC 2014）、EPT集約モデル、プロセスマイニングによるボトルネック同定。§4に適用案をまとめた。

---

## 1. 用語と問題の構造

| 用語 | 本調査での意味 |
|---|---|
| タクトタイム（tact/takt） | ライン・装置から基板（またはカセット）が1枚出てくる間隔。ディスプレイ業界の論文では「tact time」表記が多い |
| 装置サイクルタイム | 装置1台が1サイクル（搬入→処理→搬出）を回す時間。ロボット律速（transport-bound）か処理律速（process-bound）かで打ち手が変わる |
| FABサイクルタイム | 投入から完成までの滞留時間（日単位）。WIP・ディスパッチ・搬送待ちの影響が大きい |

| 階層 | 主な対象 | 代表的な手法 | 本書の節 |
|---|---|---|---|
| L1 装置内のモーション・機構 | 基板搬送ロボット、ステージ、リフタ、浮上搬送 | 軌道計画、制振、構造最適化、非接触搬送 | 2.1, 2.2 |
| L2 装置内の動作順序 | クラスタツール、インライン装置、ロードロック | ペトリネット、閉形式の周期スケジュール、MIP、待ち行列・衝突確率、バッファ設計 | 2.3–2.5 |
| （プロセス） | 蒸着、封止、露光、乾燥、ODF、LLO、検査・調整 | 装置方式・プロセス条件の改善、並列化 | 2.6, 2.7 |
| L3 ライン・ベイ間搬送 | AMHS、インラインストッカ、AGV/RGV、OHT | レイアウト最適化、ディスパッチ、強化学習、シミュレーション | 2.8, 2.9 |
| L4 工程・FAB | Array / CF / Cell / Module / OLED | GA・MIP・強化学習スケジューリング、TOC/DBR、CONWIP、リーン | 2.10 |
| 横断（データ） | 装置ログ、OEE、プロセスマイニング | イベントログ解析、EPT、ボトルネック同定 | 2.11 |

---

## 2. 事例（カテゴリ別）

> 凡例: 学術文献は主に OpenAlex・Semantic Scholar の抄録に基づいて要約しており、本文は多くが未確認です（§5参照）。「業界誌」は CiNii 由来の書誌情報のみで抄録はありません。

### 2.1 基板搬送ロボットのモーション・機構（L1）

大型化（G8→G10.5）に伴い、アームのたわみや残留振動による**整定待ち**がタクトを支配するようになった。このため、軌道計画（時間最適・ジャーク制限・最小エネルギー）、制振制御、構造の高剛性化・軽量化、同時入替えのできる多アーム構成が主な打ち手になっている。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2007 | [第10世代超大形液晶ガラス基板搬送ロボット MOTOMAN-CDL3000D 新発売（ニュースリリース）](https://www.yaskawa.co.jp/newsrelease/product/8935)<br>安川電機 / *製品ニュースリリース* | 装置内搬送 | 第10世代（2850×3050 mm）基板用。ダブルリンク式支柱・軽量化・動力伝達系改善で、同社想定パターン（カセット取出し→**ダブルアームで同時入替え**→別カセット収納→原点復帰）の**タクト37.4秒**（第8世代並み）。ロボット単体でX-θアライメントを行い専用台車を不要化、立上げ期間1/2以下。※原文確認済 |
| 2003–2009 | [第10世代液晶ガラス基板搬送クリーンロボット (ロボット&ソリューション特集)](https://openalex.org/W620315706)<br>謙太郎 田中 ほか / *技報安川電機*<br>[「ニーズに基づいたロボット開発」 第１０世代対応大型ガラス基板搬送用クリーンロボットＭＯＴＯＭＡＮ‐ＣＤＬ３０００Ｄ](https://doi.org/10.7210/jrsj.27.301)<br>Satoshi Sueyoshi / *Journal of the Robotics Society of Japan*<br>[ガラス基板搬送用真空ロボット (ロボット&ソリューション特集)](https://openalex.org/W322732104)<br>文宏 多良 ほか / *技報安川電機* | 装置内搬送 | 安川電機の技報・学会誌記事（第10世代クリーンロボット、ガラス基板用真空ロボット）。抄録なし・本文未確認 |
| 2021 | [High-Speed Handling Robot with Bionic End-Effector for Large Glass Substrate in Clean Environment](https://doi.org/10.3390/s22010149)<br>Zhengyong Liu ほか / *Sensors* | 装置内搬送 | 大型ガラス基板用高速ハンドリングロボット。減速比1:2:1で1モータ2段アームを伸展、走行速度2.5 m/s、バイオニック・エンドエフェクタ |
| 2013 | [Full Duplex Robot System for Transferring Flat Panel Display Glass](https://doi.org/10.7735/ksmte.2013.22.6.996)<br>Dong Hun Lee ほか / *Journal of the korean society of manufacturing technology engineers* | 装置内搬送 | 回転式移載に代えて双方向リニア移載機構の「全二重」ロボットを開発（搬入・搬出の並行化） |
| 2009–2025 | [Minimum-Energy Trajectory Planning for an LCD Glass-Handling Robot](https://doi.org/10.1109/icinis.2011.28)<br>Rong‐Fong Fung ほか / *International Conference on Intelligent Networks and Intelligent Systems*<br>[Trajectory planning based on minimum absolute input energy for an LCD glass-handling robot](https://doi.org/10.1016/j.apm.2013.11.017)<br>Rong‐Fong Fung ほか / *Applied Mathematical Modelling*<br>[Dynamic analysis and system identification of an LCD glass-handling robot driven by a PMSM](https://doi.org/10.1016/j.apm.2009.08.020)<br>Rong‐Fong Fung ほか / *Applied Mathematical Modelling*<br>[Dynamic formulation, identification and energy-saving control for an LCD glass-handling robot system](https://doi.org/10.1007/s40435-018-0470-7)<br>Rong‐Fong Fung ほか / *International Journal of Dynamics and Control*<br>[System Identification and Adaptive Tracking Control for a 3-DOF LCD Glass-handling Robot](https://doi.org/10.5875/ausmt.v1i1.56)<br>Rong‐Fong Fung ほか / *International Journal of Automation and Smart Technology* | モーション | PMSM駆動LCDガラスハンドリングロボットの動力学同定、高次多項式PTP軌道の最小エネルギー計画（実数値GA）、適応追従制御の一連の研究 |
| 2014 | [Time optimal trajectory planning and control of substrate handling robot](https://doi.org/10.1109/wcica.2014.7053103)<br>Jilai Song ほか / *World Congress on Intelligent Control and Automation* | モーション | 基板ハンドリングロボットの時間最適軌道計画と制御 |
| 2011 | [Asymmetric trajectory planning for vacuum robot motion](https://doi.org/10.1109/icra.2011.5980588)<br>Fengshan Zou ほか / *Proceedings - IEEE International Conference on Robotics and Automation/Proceedings* | モーション | 真空クラスタツール用ロボットに、ジャーク制限付き**非対称軌道**を適用し高速化と残留振動低減を両立 |
| 2008 | [Advanced Control Techniques for Semiconductor and Flat Panel Display Substrate Handling Robots](https://doi.org/10.3182/20080706-5-kr-1001.01139)<br>Martin Hošek ほか / *IFAC Proceedings Volumes* | モーション | 半導体・FPD基板ハンドリングロボットの高度制御手法（IFAC） |
| 2006 | [Design and Analysis of SCARA Substrate Transfer Robot for Semiconductor and FPD Processing Cluster Tools](https://doi.org/10.4028/www.scientific.net/msf.505-507.331)<br>Chin‐Horng Yau ほか / *Materials science forum* | 装置内搬送 | 半導体/FPDクラスタツール用SCARA搬送ロボットの設計・動解析。PID＋力制御で振動抑制・過渡応答改善 |
| 2012–2017 | [Finite element modal analysis of the FPD glass substrates handling robot](https://doi.org/10.1109/icma.2012.6284331)<br>Cheng Li ほか / *IEEE International Conference on Mechatronics and Automation (ICMA)*<br>[Vibration Analysis of the Large Substrate Handling Robot](https://doi.org/10.7735/ksmte.2016.25.6.498)<br>Dong Il Park ほか / *Journal of the korean society of manufacturing technology engineers*<br>[Vibration simulation of hybrid type substrate handling robot in the vacuum environment](https://openalex.org/W2121467764)<br>Dong Il Park ほか / *International Conference on Control, Automation and Systems (ICCAS)*<br>[Dynamic modeling and finite element structural optimization of glass handling robot](https://doi.org/10.1108/ijsi-08-2016-0027)<br>Chuanping Zhang ほか / *International Journal of Structural Integrity* | 機構 | 大型基板ロボットのFEモード解析・振動解析・構造最適化（高速化時のたわみ/振動対策） |
| 2015 | [Integrated Trajectory Planning and Vibration Suppression of Transfer Robots](https://openalex.org/W2274339333)<br>Wisnu Aribowo / *Institutional Repositories DataBase (IRDB)* | モーション | 搬送ロボットの軌道計画と振動抑制の統合。サイクルタイム短縮によるスループット向上を目的と明示 |
| 2001 | [Learning Control of Transfer Robot for Large Liquid Crystal Circuit Board Using Neural Network](https://doi.org/10.1299/kikaic.67.3883)<br>Toshiro Noritsugu ほか / *TRANSACTIONS OF THE JAPAN SOCIETY OF MECHANICAL ENGINEERS Series C* | モーション | ニューラルネットワークによる大型液晶基板搬送ロボットの学習制御（JSME） |
| 2008 | [THE ACTIVE PNEUMATIC-BALANCED CONTROLLED LIFTING POSITIONING SYSTEM FOR THE NEW GENERATION TFT-LCD GLASS SUBSTRATES](https://doi.org/10.5739/isfp.2008.793)<br>Mao-Hsiung Chiang ほか / *Proceedings of the JFPS International Symposium on Fluid Power* | 機構 | 新世代TFT-LCD基板リフタ（ACサーボ＋空圧バランス）で大負荷変動下の昇降を省動力化 |
| — | [制振制御ライブラリ（Sysmac Library）](https://www.fa.omron.co.jp/product/automation-systems/machine-automation-controllers/software/sysmac-library/15vibration-suppression/index.html)<br>オムロン / *製品ページ* | モーション | 検索結果の要約では「FPDストッカ台車（ガラス基板カセット）」で停止後の水平振動の整定待ちが課題、制振制御FB導入で**搬送時間2.6秒短縮**とされる。※原文はローカル・Webフェッチとも到達不可で未確認 |

### 2.2 非接触・浮上搬送とコンベア（L1）

基板の大型・薄板化で、接触による欠陥と搬送速度の両立が課題になった。エア浮上・超音波浮上による非接触搬送と、浮上時の変形・自励振動の解析が日本で特に多く研究されている。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2004 | [56.2: Contactless LCD Fab: From Technology to Implementation](https://doi.org/10.1889/1.1821365)<br>Raanan Adin ほか / *SID Symposium Digest of Technical Papers* | 非接触搬送 | CoreFlow社のエア浮上技術でファブ全体の非接触ハンドリングを実装（接触起因欠陥の排除） |
| 2010 | [Basic investigation of noncontact transportation system for large TFT-LCD glass sheet used in CCD inspection section](https://doi.org/10.1016/j.precisioneng.2010.08.010)<br>Kazuki Amano ほか / *Precision Engineering* | 非接触搬送 | CCD検査部向け大型TFT-LCDガラスの非接触搬送システムの基礎検討 |
| 2013 | [Levitation and Deformation Characteristics of Thin Glass Substrate on Non-Contact Aerostatic Conveyer](https://doi.org/10.2493/jjspe.79.559)<br>Naoki OIWA ほか / *Journal of the Japan Society for Precision Engineering* | 非接触搬送 | 大型基板を**高速に供給・検査する**ための静圧非接触コンベア上で、薄板ガラスの浮上・変形特性と予測計算法を確立 |
| 2020 | [空気圧浮上搬送装置に発生する自励振動の励振メカニズム解明と制振機構の開発（科研費 20K14683）](https://kaken.nii.ac.jp/ja/grant/KAKENHI-PROJECT-20K14683/)<br>KAKEN / *研究課題* | 非接触搬送 | 空気圧浮上搬送装置の自励振動の励振メカニズムと制振機構（日本の研究課題） |
| 2018 | [空気圧で浮上する平板の動的安定性と自励振動発生機構に関する研究](https://openalex.org/W7145805043)<br>真和 武田 / *Institutional Repositories DataBase (IRDB)* | 非接触搬送 | 空気圧で浮上する平板の動的安定性と自励振動（学位論文） |
| 2008 | [Flat Panel Display Deflection Analysis Considering Lift Force in Non-Contact Flat Panel Display Conveyer System](https://doi.org/10.3795/ksme-a.2008.32.5.451)<br>Sung-Hyen Hwang ほか / *Transactions of the Korean Society of Mechanical Engineers A* | 非接触搬送 | 非接触FPDコンベアで揚力を考慮した基板たわみ解析 |
| 2018 | [Design optimization of conveyor rollers arrangement for stable flat-panel display (FPD) glass transfer](https://doi.org/10.1007/s12206-018-0626-6)<br>Seungeun Park ほか / *Journal of Mechanical Science and Technology* | コンベア | 安定搬送のためのコンベアローラ配置の設計最適化 |
| 2012 | [超音波振動を利用した非接触ハンドリング装置によるフラットパネル基板の搬送（第5報）:基板上面をオープンスペース化したガラス基板の搬送](https://openalex.org/W618416088)<br>雄貴 曲山 ほか / *精密工学会大会学術講演会講演論文集* | 非接触搬送 | 超音波振動を用いた非接触ハンドリング装置によるFPD基板搬送（JSPE、シリーズ第5報） |
| 2003–2007 | [大型ガラス基板の高速搬送システム (特集 最新の大型FPD製造技術)](https://openalex.org/W607199965)<br>一二三 横山 / *ディスプレイ*<br>[空気浮上式ガラス基板搬送コンベア Magic Move](https://openalex.org/W2750862567)<br>大田健一 / *クリーンテクノロジー*<br>[液晶ガラス基板非接触搬送用ストッカー(貯蔵装置)に関する研究開発](https://openalex.org/W3216355887)<br>統 篠原 | 非接触搬送 | 業界誌・報告書: 大型ガラス基板の高速搬送システム（2007）、空気浮上式搬送コンベア（2007）、非接触搬送用ストッカ（2003）。本文未確認 |

### 2.3 インライン装置のタクトと「衝突確率」・バッファ設計（L2）

連続処理のインライン装置では、タクトを詰めるほど処理時間のばらつきで先行基板に追いつく（衝突・待ち）確率が上がる。これを解析的に評価し、バッファの必要数を決める日本発の研究系列がある。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2013 | [Collision Probability in an In-Line Equipment Model under Erlang Distribution](https://doi.org/10.1587/transinf.e96.d.400)<br>Eishi Chiba ほか / *IEICE Transactions on Information and Systems* | インライン | FPDのインライン装置では、**タクト（基板投入間隔）を短くするほど基板同士の衝突（追突・待ち）確率が上がる**。処理時間をアーラン分布とした衝突確率の閉形式を導出しシミュレーションと比較 |
| 2007–2011 | [Collision Probability in an Automated Production Line under Erlang Distribution](https://doi.org/10.1109/rivf.2007.369134)<br>Eishi Chiba ほか / *RIVF International Conference on Computing and Communication Technologies (RIVF)*<br>[Collision Probability in an In-Line Machines Model](https://doi.org/10.1007/978-3-642-22619-9_1)<br>Eishi Chiba ほか / *Lecture notes in computer science* | インライン | 同系列の初期モデル（自動生産ライン/インライン機械モデル） |
| 2015 | [Heuristics for the Buffer Allocation Problem with Collision Probability Using Computer Simulation](https://doi.org/10.1155/2015/424370)<br>Eishi Chiba / *Mathematical Problems in Engineering* | インライン | 衝突確率を制約にバッファ数を最小化するバッファ配置問題のヒューリスティクス（コスト・スペース削減） |
| 2018–2019 | [A Framework for Computing Collision Probability in a Parallel Machines Model](https://doi.org/10.14790/ijams.10.117)<br>Taiki OTSUKA ほか / *International Journal of Japan Association for Management Systems*<br>[Analysis of Collision Probability in a Parallel Machines Model When the Number of Jobs Is Constrained](https://doi.org/10.14790/ijams.11.111)<br>Taiki OTSUKA ほか / *International Journal of Japan Association for Management Systems*<br>[Computing Collision Probability in a Series-Parallel Machines Model](https://doi.org/10.14790/ijams.11.125)<br>Eishi Chiba ほか / *International Journal of Japan Association for Management Systems* | インライン | 並列機・直並列機モデルへの拡張（衝突確率の計算枠組み） |
| 2016 | [On the Redundancy of Delivery Time in an In-Line Machine Model](https://doi.org/10.2197/ipsjjip.24.83)<br>Eishi Chiba / *Journal of Information Processing* | インライン | インライン機械モデルにおける完了時間の冗長性（余裕）の解析 |
| 2006 | [FPD検査・リペア技術 《日立国際電気のPDP蛍光体検査装置》 バッファ機能でタクトタイムを短縮 ミクロ/マクロ検査の同時実行が可能](https://openalex.org/W2418869136)<br>鈴木兵庫 | 検査装置 | 日立国際電気のPDP蛍光体検査装置: **バッファ機能でタクトタイム短縮**、ミクロ/マクロ検査の同時実行（業界誌） |

### 2.4 クラスタツール（マルチチャンバ真空装置）の内部スケジューリング（L2）

CVD・スパッタ・OLED蒸着などの真空装置では、搬送ロボットとチャンバ群からなるクラスタ構成が一般的である。半導体分野で発達した理論（単腕・双腕ロボット、スワップ、滞在時間制約、マルチクラスタ）はディスプレイ装置にもそのまま適用でき、明示的にディスプレイ製造を対象に含める研究もある（Ahn & Kim 2024）。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 1996 | [Single-wafer cluster tool performance: an analysis of the effects of redundant chambers and revisitation sequences on throughput](https://doi.org/10.1109/66.536110)<br>T.L. Perkinson ほか / *IEEE Transactions on Semiconductor Manufacturing* | クラスタツール | 冗長チャンバと再訪問（リエントラント）順序がスループットに与える影響を解析（古典） |
| 2002 | [A generic model for cluster tool throughput time and capacity](https://doi.org/10.1109/asmc.1994.588245)<br>Samuel C. Wood ほか / *ASMC proceedings* | クラスタツール | ツール内スループット時間を T+l·t で近似。処理中に次ロットをロードできれば**約10%**のスループット向上を予測、最大スループットは 1/t |
| 2006 | [Cycle time reduction at cluster tool in semiconductor wafer fabrication](https://doi.org/10.1109/eptc.2006.342794)<br>Aye Swe ほか / *IEEE Electronics Packaging Technology Conference (EPTC)* | クラスタツール | シミュレーションで、成膜チャンバ数・ロボットグリッパ数・クリーニング周期・MTTF/MTTRがサイクルタイムの主要因と特定 |
| 2003 | [Scheduling analysis of time-constrained dual-armed cluster tools](https://doi.org/10.1109/tsm.2003.815203)<br>Ja-Hee Kim ほか / *IEEE Transactions on Semiconductor Manufacturing* | クラスタツール | 時間制約付き双腕クラスタツールのスケジュール可能な処理時間範囲を導出。スワップ動作を修正しアーム上での待機を許容 |
| 2008 | [A Petri Net Method for Schedulability and Scheduling Problems in Single-Arm Cluster Tools With Wafer Residency Time Constraints](https://doi.org/10.1109/tsm.2008.2000425)<br>Naiqi Wu ほか / *IEEE Transactions on Semiconductor Manufacturing* | クラスタツール | 単腕・ウェハ滞在時間制約のペトリネットモデルと閉形式の最適周期スケジュール |
| 2009 | [A Closed-Form Solution for Schedulability and Optimal Scheduling of Dual-Arm Cluster Tools With Wafer Residency Time Constraint Based on Steady Schedule Analysis](https://doi.org/10.1109/tase.2008.2008633)<br>Naiqi Wu ほか / *IEEE Transactions on Automation Science and Engineering* | クラスタツール | 双腕・滞在時間制約の閉形式解（スケジュール可能性と最適スケジュール） |
| 2008–2010 | [Optimal Scheduling of Multicluster Tools With Constant Robot Moving Times, Part I: Two-Cluster Analysis](https://doi.org/10.1109/tase.2010.2046891)<br>Wai Kin Victor Chan ほか / *IEEE Transactions on Automation Science and Engineering*<br>[Steady-State Throughput and Scheduling Analysis of Multicluster Tools: A Decomposition Approach](https://doi.org/10.1109/tase.2007.906678)<br>Jingang Yi ほか / *IEEE Transactions on Automation Science and Engineering* | マルチクラスタ | マルチクラスタツールの最小サイクルタイムの閉形式、分解法による定常スループット解析 |
| 2024 | [Scheduling Dual-Arm Multi-Cluster Tools With Residency Time Constraints Beyond Swap-Based Strategies and Module-Bound Regions](https://doi.org/10.1109/lra.2024.3469823)<br>Xin Li ほか / *IEEE Robotics and Automation Letters* | マルチクラスタ | スワップ戦略を超える動作系列で、従来スケジュール不能とされた例を解決（RA-L 2024） |
| 2024 | [A Novel Mixed Integer Programming Model With Precedence Relation-Based Decision Variables for Non-Cyclic Scheduling of Cluster Tools](https://doi.org/10.1109/tase.2024.3386562)<br>Jeongsun Ahn ほか / *IEEE Transactions on Automation Science and Engineering* | クラスタツール | **半導体・ディスプレイ製造**のクラスタツールで、小ロット化で増える過渡・非周期区間を時間付きペトリネット＋先行関係変数のMIPで最適化 |
| 2013 | [Deadlock Avoidance Scheduling for Dual-armed Cluster Tools by Petri Net Decomposition Approach](https://doi.org/10.9746/sicetr.49.479)<br>Izuru MATSUMOTO ほか / *Transactions of the Society of Instrument and Control Engineers* | クラスタツール | 双腕クラスタツールのデッドロック回避スケジューリング（ペトリネット分解法、計測自動制御学会論文集） |
| 2024 | [Cyclic Scheduling of Single-arm Cluster Tools with Equipment Front-End Module and One-in-one-out Loadlocks](https://doi.org/10.1109/case59546.2024.10711364)<br>Bao Ying Huang ほか / *IEEE International Conference on Automation Science and Engineering (CASE)*<br>[Collaborative Scheduling for Single-Arm Cluster Tools With an Equipment Front-End Module Subject to Chamber Cleaning Requirements](https://doi.org/10.1109/tsmc.2024.3409727)<br>Baoying Huang ほか / *IEEE Transactions on Systems Man and Cybernetics Systems* | クラスタツール | EFEM・ロードロックを含む単腕クラスタツールの周期スケジュール閉形式、チャンバクリーニングを含む協調スケジューリング。ボトルネック特定にも利用 |
| 2010 | [Analysis of circular cluster tools: Transient behavior and semiconductor equipment models](https://doi.org/10.1109/coase.2010.5584530)<br>Young-Hun Ahn ほか / *IEEE International Conference on Automation Science and Engineering (CASE)* | クラスタツール | 円形クラスタツールの過渡挙動と装置モデル |
| 2001–2017 | [Scheduling in dual gripper robotic cells for productivity gains](https://doi.org/10.1109/70.938389)<br>Suresh P. Sethi ほか / *IEEE Transactions on Robotics and Automation*<br>[A review of recent theoretical development in scheduling dual-gripper robotic cells](https://doi.org/10.1080/00207543.2017.1397792)<br>Chelliah Sriskandarajah ほか / *International Journal of Production Research* | ロボットセル | デュアルグリッパ・ロボットセルの定常サイクルタイム解析（シングル比の優位性）とその理論レビュー。基板の同時入替えの理論的裏付け |
| 2025 | [Scheduling a dual-arm robotic two-cluster tool in the event of a process module failure](https://doi.org/10.1016/j.eswa.2025.129415)<br>QingHua Zhu ほか / *Expert Systems with Applications* | マルチクラスタ | プロセスモジュール故障時の双腕2クラスタツールの再スケジューリング |
| 2017 | [On Scheduling a Photolithography Process Containing Cluster Tools](https://arxiv.org/abs/1708.09488)<br>*arXiv:1708.09488* | リソ工程 | 単体装置とクラスタツールが混在するフォトリソ工程（フレキシブルフローショップ）のスケジューリング |

### 2.5 ロードロック・真空排気/ベント時間の短縮（L2）

真空装置のタクトでは、大気⇔真空の切替（ポンプダウン・ベント）が律速になりやすい。高速化に伴う熱衝撃・パーティクルといった副作用への対策も併せて研究されている。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2011 | [Aspects of fast load lock designs in vacuum manufacturing equipment](https://doi.org/10.1116/1.3528543)<br>M.D. Bijker ほか / *Journal of Vacuum Science & Technology A Vacuum Surfaces and Films* | ロードロック | 真空成膜装置のスループット向上には高速ロードロックが不可欠。粘性流〜遷移域〜分子流の排気速度計算でポンプダウン時間を見積もる設計論 |
| 2022 | [Investigations of Fast Vacuum Pump-Down Processes Between Parallel Isothermal Disks](https://doi.org/10.1109/tsm.2022.3177697)<br>Dongchi Yu ほか / *IEEE Transactions on Semiconductor Manufacturing* | ロードロック | 高速ポンプダウン時の急激な温度低下（熱衝撃・凝縮汚染）をCFDで解析（高スループット・ロードロック想定） |
| 2008 | [Advanced diffuser technology helps reduce vent-up times while maintaining wafer integrity on vacuum tools loadlock chambers](https://doi.org/10.1117/12.780668)<br>Chris Vroman ほか / *Proceedings of SPIE, the International Society for Optical Engineering/Proceedings of SPIE* | ロードロック | ディフューザ技術でベント時間を短縮しつつ基板への影響を抑制 |
| 2023 | [Faster Cycle Times Boost Throughput and Profitability in Load Lock Processes](https://doi.org/10.14332/svc23.proc.0021)<br>Flowserve ほか / *SVC ... Annual Technical Conference proceedings - Society of Vacuum Coaters. Technical Conference/Proceedings of the annual technical conference/Society of Vacuum Coaters Technical Conference proceedings* | ロードロック | ロードロック工程のサイクル短縮によるスループット・収益性向上（真空機器メーカー） |
| 2010 | [Reducing Particle Contamination During Pump-down in Load Lock Chamber](https://doi.org/10.3131/jvsj2.53.568)<br>Hiroyuki Kobayashi / *Journal of the Vacuum Society of Japan* | ロードロック | ポンプダウン時のパーティクル汚染低減（高速排気の副作用対策、真空学会誌） |
| 1994 | [Turbo pumped loadlocks increase throughput](https://doi.org/10.1016/0961-1290(94)90101-5)<br>*III-Vs Review* | ロードロック | ターボ排気ロードロックでスループット向上（1994） |

### 2.6 プロセス・装置方式によるタクト短縮（蒸着・封止・露光・乾燥・ODF・LLO）

装置の構成要素（蒸発源、露光方式、乾燥ノズルなど）を変えて1枚あたりの処理時間そのものを縮める取り組み。OLED蒸着では「材料利用率とタクト」が同時に評価軸になっている。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2008 | [In‐line manufacturing tool using belt‐source evaporation techniques for large‐sized OLED devices](https://doi.org/10.1889/1.2896325)<br>Changhun Chriss Hwang / *Journal of the Society for Information Display* | OLED蒸着 | ベルト蒸発源のインライン装置: 膜厚均一性3%、材料利用率80%超を**1分TACT**で実現。「OLED製造で最重要なのは材料利用率とTACT」 |
| 2006–2019 | [Belt source and in‐line manufacturing equipment for very large‐size AMOLED](https://doi.org/10.1080/15980316.2006.9652015)<br>Changhun Chriss Hwang ほか / *Journal of Information Display*<br>[47.3: Plane Source and In‐Line Deposition System for OLED Manufacturing](https://doi.org/10.1889/1.2433296)<br>Changhun Chriss Hwang / *SID Symposium Digest of Technical Papers*<br>[46.3: OLED Manufacturing System Equipped by Planar Evaporation Source](https://doi.org/10.1889/1.3500563)<br>Eishi Fujimoto ほか / *SID Symposium Digest of Technical Papers*<br>[67‐3: Unique Belt Plane Source Evaporation Techniques for the Mass Production of 2250ppi AMOLED and 77” QD OLED TV](https://doi.org/10.1002/sdtp.13082)<br>Changhun Chriss Hwang ほか / *SID Symposium Digest of Technical Papers* | OLED蒸着 | ベルト源/面蒸発源とインライン装置の系譜（超大型AMOLED、2250 ppi、12Gガラス） |
| 2020 | [61‐4: Invited Paper: Development of the OLED Mass‐Production System](https://doi.org/10.1002/sdtp.14020)<br>Eiichi Matsumoto / *SID Symposium Digest of Technical Papers* | OLED蒸着 | キヤノントッキの量産蒸着システム。G8H OLED-TV用インライン装置、縦型G6F装置 |
| 2025 | [18‐1: Development of a Linear Nozzle Source for 10.5G White OLED Mass Production System](https://doi.org/10.1002/sdtp.18126)<br>Myung-Woon Choi ほか / *SID Symposium Digest of Technical Papers* | OLED蒸着 | 10.5G（2940×3380 mm）WOLED用リニアノズル源: 均一性±1%で**タクト70秒**、14日連続で安定、材料効率76.4% |
| 2003–2024 | [69‐4: Collimating and Recycling Linear Evaporation Source for AMOLED Mass Production](https://doi.org/10.1002/sdtp.15648)<br>Sungmoon Kim ほか / *SID Symposium Digest of Technical Papers*<br>[19‐3: Development and Evaluation of G6H Collimating & Recycling Linear Source for AMOLED Mass Production](https://doi.org/10.1002/sdtp.17028)<br>Sungmoon Kim ほか / *SID Symposium Digest of Technical Papers*<br>[52.4: The High Deposition Rate and High Material Yield Evaporation Method for OLED Layers](https://doi.org/10.1889/1.1832552)<br>Eiji Matsumoto ほか / *SID Symposium Digest of Technical Papers* | OLED蒸着 | コリメート＆リサイクル型リニア源（G6H）、高成膜レート・高材料歩留まり蒸着法 |
| 2009 | [63.1: Responsive Vacuum Deposition Technology for Cost‐Effective OLED Manufacturing](https://doi.org/10.1889/1.3256954)<br>Michael Long ほか / *SID Symposium Digest of Technical Papers* | OLED蒸着 | 蒸発の高速中断・再開（応答性）により、インライン/クラスタ両構成で成膜コストを低減 |
| 2007 | [有機ELが変えるFPDのトレンド アルバックの本格量産向け有機EL製造装置 新型リニアソース,低ダメージ構造などの開発で高効率生産,安定性,大型基板への対応可能に](https://openalex.org/W3023907443)<br>清水聡 / *Semiconductor FPD World* | OLED蒸着 | アルバックの量産向け有機EL製造装置（新型リニアソース、高効率生産）。業界誌 |
| 2015 | [Fast spatial atomic layer deposition of Al2O3 at low temperature (<100 °C) as a gas permeation barrier for flexible organic light-emitting diode displays](https://doi.org/10.1116/1.4934752)<br>Hagyoung Choi ほか / *Journal of Vacuum Science & Technology A Vacuum Surfaces and Films* | OLED封止 | 空間分割ALD（70 Å/min）でフレキシブルOLEDの薄膜封止を2G基板で実証（高スループット化） |
| 2021 | [Organic/Inorganic Hybrid Thin-Film Encapsulation Using Inkjet Printing and PEALD for Industrial Large-Area Process Suitability and Flexible OLED Application](https://doi.org/10.1021/acsami.1c12253)<br>Byoung‐Hwa Kwon ほか / *ACS Applied Materials & Interfaces* | OLED封止 | インクジェット＋PEALDのハイブリッド薄膜封止で、厚いPECVD膜を薄いAl2O3に置換（量産適合性） |
| 2014–2022 | [30.2: Invited Paper: Advancements in Inkjet Printing for OLED Mass Production](https://doi.org/10.1002/j.2168-0159.2014.tb00108.x)<br>Conor F. Madigan ほか / *SID Symposium Digest of Technical Papers*<br>[33‐3: Invited Paper: Research and Applications of Inkjet Printing for OLED Mass Production](https://doi.org/10.1002/sdtp.15505)<br>Valerie Gassend ほか / *SID Symposium Digest of Technical Papers* | OLED印刷 | インクジェット印刷OLEDの量産化に向けた装置課題（パーティクル、環境、保守性） |
| 2001 | [56.3: Development of One Drop Fill Technology for AM‐LCDs](https://doi.org/10.1889/1.1831814)<br>Hiroyuki Kamiya ほか / *SID Symposium Digest of Technical Papers* | LCDセル | **ODF（液晶滴下）**: 液晶注入と貼り合わせを統合し、液晶ロス削減・製造時間短縮・工程簡素化 |
| 1998 | [Large-area high-throughput high-resolution lithography systems for flat-panel displays and microelectronic modules](https://doi.org/10.1117/12.309573)<br>Kanti Jain ほか / *Proceedings of SPIE, the International Society for Optical Engineering/Proceedings of SPIE* | 露光 | 六角形シームレス走査で大面積・高スループットの投影露光 |
| 2024 | [Overlay results on halftone FPD photomasks with an advanced high-productivity lithography system](https://doi.org/10.1117/12.3034725)<br>Konrad F. Rössler ほか / *SPIE Photomask Technology Conference* | 露光 | FPDフォトマスク描画機（VPG+ 1400）: 最大2900 mm²/minの高速露光と重ね合わせ精度 |
| 2015 | [Control System Design of FPD Exposure Apparatus by Taking Account of Coupling between Axes](https://doi.org/10.1299/jsmemovic.2015.14.178)<br>Yuta Yagisawa ほか / *The Proceedings of the Symposium on the Motion and Vibration Control* | 露光 | FPD露光装置ステージの軸間干渉を考慮したゲインスケジュールドLQ（高速移動時の制御性能劣化対策） |
| 2018 | [Lens thermal behavior based exposure process control for flat panel display lithographic tools](https://doi.org/10.1109/cstic.2018.8369205)<br>Zhiyong Yang ほか / *China Semiconductor Technology International Conference (CSTIC)* | 露光 | FPD露光機のレンズ熱挙動に基づく露光プロセス制御 |
| 1995–2006 | [大型LCDテレビ用コータ&デベロッパ技術と装置 : 進化するコータ&デベロッパ一貫ライン (特集 大型FPD製造装置と技術)](https://openalex.org/W405412061)<br>昌弘 稲塚 / *ディスプレイ*<br>[カラ-フィルタ材料省液型塗布装置--材料液の利用効率を上げ,同時にタクトタイムを向上させる (′95年版液晶デバイスのすべて ) -- (LCD製造装置)](https://openalex.org/W415232222)<br>義博 中村 / *電子技術*<br>[インライン型プラズマCVD装置--大型パネルへの対応,高生産性の実現 (′95年版液晶デバイスのすべて ) -- (LCD製造装置)](https://openalex.org/W588866765)<br>隆 吉田 / *電子技術* | 塗布/CVD | 業界誌: 大型LCD用コータ&デベロッパ一貫ライン（2006）、CF材料省液型塗布装置でタクト向上（1995）、インライン型プラズマCVDで高生産性（1995） |
| 2022 | [Air-knife design for improved drying efficiency in manufacturing flat-panel displays](https://doi.org/10.1093/jcde/qwac058)<br>Seungeun Park ほか / *Journal of Computational Design and Engineering* | 洗浄乾燥 | 搬送速度の高速化に伴う乾燥不足に対し、エアナイフ形状をCFD最適化して**乾燥効率約30%向上**（搬送速度＝生産性の制約を緩和） |
| 2014–2020 | [Laser lift-off systems for flexible-display production](https://doi.org/10.1080/15980316.2014.881428)<br>Ralph Delmdahl ほか / *Journal of Information Display*<br>[9‐2: Manufacturing Process for Mass Production of Micro‐LED Displays and High‐Speed and High‐Yield Laser Lift‐Off Systems](https://doi.org/10.1002/sdtp.13814)<br>Koichi Kajiyama ほか / *SID Symposium Digest of Technical Papers* | レーザー | フレキシブルディスプレイ用レーザーリフトオフ装置、マイクロLED量産用の高速・高歩留まりLLO |

### 2.7 検査・リペア・調整工程

検査・リペア・ガンマ調整・エージングは、工程数が多いうえに基板の大型化で処理時間が伸びやすく、ボトルネックになりがちである。主な打ち手は、並列化（マルチヘッド、並列処理）、ステージの高速化と制振、アルゴリズムの短手数化、サンプリングの最適化。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2005 | [63.4: Invited Paper: Issues and Challenges Associated with Electrical Testing of Large LCD‐TV Arrays](https://doi.org/10.1889/1.2036368)<br>J. Craig Hunter ほか / *SID Symposium Digest of Technical Papers* | アレイ検査 | Gen6/7/8の大型LCD-TVアレイ電気検査で「大型化・高精細化の中で高速化と検出力を両立」するための装置開発（電子線アレイテスタ） |
| 2004 | [スループットを大幅に向上する第6/第7世代電子ビームLCDアレイ検査装置 (特集 FPDの検査・測定技術)](https://openalex.org/W645652618)<br>Matthias J. Brunner / *ディスプレイ* | アレイ検査 | 第6/第7世代電子ビームLCDアレイ検査装置のスループット大幅向上（業界誌） |
| 2006 | [Novel high speed and sensitivity array test system for LTPS LCD and OLED](https://openalex.org/W3033166055)<br>Kiyoshi Chikamatsu ほか / *한국정보디스플레이학회:학술대회논문집* | アレイ検査 | LTPS LCD/OLED向けの高速・高感度アレイテストシステム |
| 2012 | [AOI Multi-Core Parallel System for TFT-LCD Defect Detection](https://doi.org/10.4028/www.scientific.net/amr.472-475.2325)<br>Hua Zhong Li ほか / *Advanced materials research* | AOI | AOIの画像処理をマルチコア並列（OpenMP/MPI）化し、大型・高速オンライン検査要求に対応 |
| 2013 | [Development of multi head review system using the planar stage](https://doi.org/10.1109/icma.2013.6618059)<br>Seokho Lee ほか / *IEEE International Conference on Mechatronics and Automation (ICMA)* | レビュー | 平面ステージ上の**マルチヘッド**化でレビュー（検査）生産性を向上。ヘッド間衝突回避アルゴリズムも提案 |
| 2007–2014 | [Design and vibration control of a notch-based compliant stage for display panel inspection applications](https://doi.org/10.1016/j.jsv.2014.01.012)<br>Wei-Chih Wang ほか / *Journal of Sound and Vibration*<br>[High-Performance Scan-Type Stage for Large Substrates](https://doi.org/10.1557/proc-1030-g03-02)<br>Ohno Takashi ほか / *MRS Proceedings* | ステージ | パネル検査用コンプライアントステージの振動制御、大型基板用高性能スキャン型ステージ |
| 2008 | [歩留り向上への必須プロセス FPDリペア・検査 NTN,新機能でCFリペア装置をバージョンアップ さらなるタクトタイムの短縮と高精度化を実現 新開発のFPDリペア装置による展開にも期待](https://openalex.org/W3206345248)<br>吉田信二 / *Semiconductor FPD World*<br>[FPD産業が新たな局面へ 生産性向上の鍵がここに NTN,リペア装置の生産性をさらに向上 駆動系の全面的な見直しや塗布針搭載数の増大 改善に向けた飽くなき戦いが続く](https://openalex.org/W3119660337)<br>清水聡 / *Semiconductor FPD World* | リペア | NTNのCFリペア装置: **タクトタイム短縮**と高精度化、駆動系の全面見直し・塗布針搭載数の増加（業界誌） |
| 2026 | [99‐3: Deep Learning‐Driven Robotic Process Automation for Defect Detection and Automated Repair in TFT‐LCD Manufacturing](https://doi.org/10.1002/sdtp.70001_373)<br>Yifan Li ほか / *SID Symposium Digest of Technical Papers* | リペア | YOLOv7＋RPAでCFリペア装置の欠陥検出（mAP@0.5 96.9%）と自動化、応答時間短縮 |
| 2026 | [Agentic AI for dynamic Aging & Test sampling optimization and High-Performance defect detection in TFT-LCD Industry](https://doi.org/10.1016/j.aei.2026.105192)<br>Ming-Sung Shih ほか / *Advanced Engineering Informatics* | エージング | エージング＆テスト工程のサンプリングをAgentic AIで動的最適化 |
| 2008 | [Aging time reduction to increase the production line capacity of LCD television](https://openalex.org/W49819547)<br>Alba Gil González / *UPCommons institutional repository (Universitat Politècnica de Catalunya)* | エージング | LCD-TVのエージング時間短縮で、ライン延長投資なしに生産能力を増強（学位論文、ソニー事例） |
| 2008 | [Bayesian Estimation of Defect Inspection Cycle Time in TFT-LCD Module Assembly Process](https://openalex.org/W171267029)<br>Chien-wen Shen / *Lecture notes in computer science*<br>[Cycle Time Forecasting Models for Defect Inspection Process in TFT-LCD Module Assembly](https://openalex.org/W87581076)<br>Chien-wen Shen / *Engineering letters* | 目視検査 | モジュール工程の目視欠陥検査サイクルタイムを予測（ベイズネット等。WIP・スループット・歩留・品種数を説明変数） |
| 2019–2020 | [P‐6.14: A Fast Gamma tuning algorithm based on machine learning](https://doi.org/10.1002/sdtp.13650)<br>Ruan Yan lang ほか / *SID Symposium Digest of Technical Papers*<br>[81‐3: Display Graylevel Gamma Tuning Algorithm and System Implementation](https://doi.org/10.1002/sdtp.14098)<br>Peng Xu ほか / *SID Symposium Digest of Technical Papers* | ガンマ調整 | OLEDガンマ調整の探索ステップ・時間の最小化（機械学習、自己適応学習） |
| 2008 | [Automated Fast and Accurate Display Calibration Using ADT Compensated LCD for Mobile Phone](https://doi.org/10.1093/ietele/e91-c.10.1604)<br>C.-H. HAN ほか / *IEICE Transactions on Electronics* | キャリブレーション | 携帯電話LCDの自動・高速ディスプレイキャリブレーション |
| 2024 | [42‐3: Intelligent Color Calibration Scheme for LCD Displays: A Cost‐Efficient and Industry‐Applicable Method](https://doi.org/10.1002/sdtp.17083)<br>Yuefeng Su ほか / *SID Symposium Digest of Technical Papers* | 色校正 | LUTによる色校正で白色度差面積を46.6%改善しつつ、**生産タクトへの影響を最小化** |

### 2.8 モジュール工程・組立ライン

モジュール工程は労働集約的な多機種混流ラインのため、ラインバランシングと組立スケジューリングが中心テーマになる。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2011 | [Multi-objective optimization of yield rate and tact time of ACF in the TFT-LCD short-bar attach process using the fuzzy dominant directed graph method](https://doi.org/10.1177/0954405411399714)<br>J-L Kuo ほか / *Proceedings of the Institution of Mechanical Engineers Part B Journal of Engineering Manufacture* | ACF貼付 | ショートバーACF貼付工程の**歩留とタクトタイムの多目的最適化**（ファジー有向グラフ法） |
| 2014 | [Optimal Yield Rate in ACF Cutting Process of TFT-LCD Module Using Orthogonal Particle Swarm Optimization Based on Response Surface Design](https://doi.org/10.1016/s1665-6423(14)71675-x)<br>Jian‐Long Kuo ほか / *Journal of Applied Research and Technology* | ACF切断 | ACF切断工程の歩留最適化（直交PSO） |
| 2019 | [Applying two-phase adaptive genetic algorithm to solve multi-model assembly line balancing problems in TFT–LCD module process](https://doi.org/10.1016/j.jmsy.2019.05.009)<br>James C. Chen ほか / *Journal of Manufacturing Systems* | ライン編成 | 労働集約・多機種混流のモジュール工程で、配置とラインバランシングを2段階適応GAで同時最適化 |
| 2015–2017 | [Balancing and simulation of assembly line in an LCD manufacturing company](https://doi.org/10.1109/icmsao.2015.7152254)<br>Sinem Büyüksaatçı Kiriş ほか / *International Conference on Modeling, Simulation, and Applied Optimization*<br>[The Balancing of LCD Panel Assembly-Line with the Effect of Operation Elements Coordination](https://doi.org/10.1109/icisce.2017.153)<br>Xinmin Zhang ほか / *International Conference on Information Science and Control Engineering* | ライン編成 | LCD組立ラインのバランシング（シミュレーション比較、作業要素協調を考慮したカオスPSO） |
| 2007–2010 | [A Study for Optimizing LCD Display Frame Assembly Process](https://doi.org/10.5762/kais.2010.11.10.3654)<br>Cheol-Ho Yoon / *Journal of the Korea Academia-Industrial cooperation Society*<br>[LCD 모듈 조립라인의 공정 자동화 설계](https://openalex.org/W1928204638)<br>송춘삼 ほか / *한국공작기계학회 논문집* | 組立 | LCDフレーム組立工程の最適化、LCDモジュール組立ラインの工程自動化設計（韓国） |
| 2014 | [A Multiobjective Hybrid Genetic Algorithm for TFT-LCD Module Assembly Scheduling](https://doi.org/10.1109/tase.2014.2316193)<br>Che-Wei Chou ほか / *IEEE Transactions on Automation Science and Engineering* | スケジューリング | モジュール組立をフレキシブル・ジョブショップとして多目的ハイブリッドGA（メイクスパン・納期遅れ等） |
| 2008–2019 | [Dispatching problems for parallel machines in the TFT‐LCD assembly process](https://doi.org/10.1111/itor.12760)<br>Jyh‐Wen Ho ほか / *International Transactions in Operational Research*<br>[A rework-based dispatching algorithm for module process in TFT-LCD manufacture](https://doi.org/10.1080/00207540802471264)<br>Hyun Joon Shin ほか / *International Journal of Production Research* | ディスパッチ | 組立工程の並列機ディスパッチ、リワークを考慮したモジュール工程ディスパッチ |
| 2017 | [TFT-LCD module cell layout design using simulation and fuzzy multiple attribute group decision-making approach](https://doi.org/10.1016/j.asoc.2017.10.026)<br>Yi-Shan Liu ほか / *Applied Soft Computing* | レイアウト | シミュレーション＋ファジー多属性意思決定によるモジュールセルのレイアウト設計 |
| 2023 | [Data-Driven Process Improvement of a LOCA Dispensing Station in an Optical Bonding Process](https://doi.org/10.46254/eu6.20230114)<br>Rui Oliveira ほか / *International Conference on Industrial Engineering and Operations Management (IEOM)* | 光学貼合 | 車載FPDの光学ボンディング（LOCA塗布ステーション）をDMAICで改善。**非構造の装置ログファイルから情報抽出** |
| 2014 | [運用六標準差手法於改善液晶面板產業(TFT-LCD)中模組前段製程(JI Process)之改機後4小時內快速提升嫁動率](https://doi.org/10.6837/ncnu.2014.00257)<br>黃峻彬 | 段取り | シックスシグマでモジュール前段（JI）工程の段取り替え後4時間以内の稼働率立上げを改善 |

### 2.9 AMHS・ストッカ・搬送車（L3）

ディスプレイFABはカセット（基板10〜30枚）単位でストッカ・RGV・AGV・OHSを使って搬送するため、ストッカの能力がFAB全体の性能を直接左右する。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2006 | [Introduction to Automated Material Handling Systems in LCD Panel Production Lines](https://doi.org/10.1109/coase.2006.326884)<br>Young Jae Jang ほか / *IEEE International Conference on Automation Science and Engineering (CASE)* | AMHS | LCDパネルラインのAMHS概説。プロセス装置は大きく進化したが、AMHSは10年前と同じコンセプトのままと指摘 |
| 2010–2026 | [The machine layout within a TFT-LCD bay with a multiple-stacker crane in-line stocker](https://doi.org/10.1080/00207543.2011.653591)<br>Ying‐Chin Ho ほか / *International Journal of Production Research*<br>[The machine layout within a TFT-LCD bay with an in-line stocker system and an RGV system](https://doi.org/10.1109/iccie.2010.5668259)<br>Ying‐Chin Ho ほか / *International Conference on Computers and Industrial Engineering*<br>[Optimizing machine layouts in smart TFT-LCD manufacturing bays with integrated in-line stocker and RGV-based material handling systems](https://doi.org/10.1007/s00170-026-19220-0)<br>Teng-Sheng Su ほか / *The International Journal of Advanced Manufacturing Technology*<br>[Efficient Machine Layout Design Method with a Fuzzy Set Theory within a Bay in a TFT-LCD Plant](https://doi.org/10.1016/j.promfg.2017.07.325)<br>Teng-Sheng Su ほか / *Procedia Manufacturing* | インラインストッカ | ベイ内インラインストッカ（複数スタッカクレーン・RGV）を前提とした装置レイアウト最適化 |
| 2023–2024 | [A study on the control problem of stacker cranes in the in-line stocker of a TFT-LCD bay](https://doi.org/10.1007/s00170-024-13183-w)<br>Ying‐Chin Ho ほか / *The International Journal of Advanced Manufacturing Technology*<br>[A Combined Scheduling and Simulation Method to Analyze the Performance of the Dual-Robot In-Line Stocker](https://doi.org/10.1007/978-3-031-18641-7_21)<br>Jaewoo Chung / *Lecture notes in production engineering* | インラインストッカ | インラインストッカのスタッカクレーン制御問題、デュアルロボット・インラインストッカの性能分析（計画＋シミュレーション） |
| 2018 | [Dynamic Scheduling of the Dual Stocker System Using Reinforcement Learning](https://doi.org/10.1007/978-3-319-99704-9_59)<br>Seol Hwang ほか / *IFIP advances in information and communication technology* | ストッカ | 1軌道2クレーンのデュアルストッカを強化学習で動的スケジューリング（ストッカ性能がFAB性能を直接左右） |
| 2026 | [Bayesian Optimization for Weight-based Dispatching of Stocker Systems in a Display Fab](https://doi.org/10.11627/jksie.2026.49.2.142)<br>Jonghyeon Chun ほか / *Journal of Society of Korea Industrial and Systems Engineering* | ストッカ | ディスプレイFABストッカの重み付きディスパッチ則の重みをシミュレーション＋ベイズ最適化で探索 |
| 2018 | [An Efficient Algorithm for Improving Detour in OLED FAB](https://doi.org/10.11627/jkise.2018.41.3.120)<br>Dong So Kim ほか / *Journal of Society of Korea Industrial and Systems Engineering* | AMHS | OLED FAB（基板550×650→1500×1850 mm）でAMHSの迂回搬送を改善するアルゴリズム |
| 2010–2012 | [Evaluation of automated guided vehicle systems in thin film transistor liquid crystal display (TFT-LCD) Array manufacturing process](https://doi.org/10.5897/sre11.1991)<br>Wei Nai Chieh ほか / *Scientific Research and Essays*<br>[TFT-LCD Array區自動搬運系統效率改善研究-以I公司薄膜製程區為例](https://openalex.org/W1583725122)<br>陳鏞企<br>[Vehicle Scheduling for TFT-LCD Central Handling System](https://openalex.org/W2392131937)<br>Jinsong Bao / *Machine Design and Research* | AGV/搬送車 | Array工程のAGV評価（ベイ間搬送過多が性能を劣化）、自動搬送の効率改善、中央搬送システムの車両スケジューリング |
| 2011 | [Online Planning for a Material Control System for Liquid Crystal Display Manufacturing](https://doi.org/10.1609/icaps.v21i1.13456)<br>Minh Do ほか / *Proceedings of the International Conference on Automated Planning and Scheduling* | MCS | LCD工場のマテリアル制御システム（MCS）にモデルベースのオンラインプランニングを適用（PARCの共同プロジェクト） |
| 2008–2011 | [A framework for integrated simulation of production and material handling systems of TFT-LCD fab](https://openalex.org/W2418057766)<br>Eunhye Song ほか / *Summer Computer Simulation Conference*<br>[TFT-LCD 생산 라인의 In-Line Stocker 성능 분석을 위한 시뮬레이션 모델](https://openalex.org/W1925302594)<br>정병희 ほか / *대한산업공학회 춘계공동학술대회 논문집*<br>[TFT-LCD 라인 In-Line Stocker 의 시뮬레이션 모델](https://openalex.org/W2110122483)<br>구시정 ほか / *대한산업공학회 추계학술대회 논문집* | シミュレーション | 生産とマテハンの統合シミュレーション、インラインストッカ性能分析のシミュレーションモデル（韓国） |
| 2011 | [A GA-based method to reduce material handling: the case of TFT-LCD array Fabs in Taiwan](https://doi.org/10.1080/00207543.2010.495086)<br>Shian‐Shyong Tseng ほか / *International Journal of Production Research* | マテハン戦略 | GAベースのマテハン戦略でFIFOを改善し製造時間を短縮（台湾大手パネル工場の実データ） |
| 2013 | [A simulation analysis for evaluating TFT-LCD fab capacity expansion with a distant transportation problem](https://doi.org/10.1080/00207543.2013.847981)<br>Chia-Yen Lee ほか / *International Journal of Production Research* | 能力計画 | 遠隔搬送を伴うファブ能力拡張をDESで評価（スループット・CT・稼働率） |
| 2023 | [Reinforcement Learning of Display Transfer Robots in Glass Flow Control Systems: A Physical Simulation-Based Approach](https://arxiv.org/abs/2310.07981)<br>H. Lee, C. Kim, S.-W. Kim / *arXiv:2310.07981* | 搬送ロボット | ディスプレイ製造の搬送ロボットによるガラス流量制御を、**物理シミュレーション環境＋深層強化学習**で最適化。実工程の異なるロボット種で実現可能性を検証 |
| 2023 | [Optimized Task Planning of Transfer Robots Using Reinforcement Learning](https://doi.org/10.1007/978-3-031-43670-3_41)<br>Ji Whan Park ほか / *IFIP advances in information and communication technology* | 搬送ロボット | 搬送ロボットのタスク計画を強化学習で最適化（APMS 2023） |
| 2018 | [Maximizing traffic flow of automated guided vehicles based on Jamology and applications](https://doi.org/10.1177/1687814018812299)<br>Kenji Kumagai ほか / *Advances in Mechanical Engineering* | AGV | 渋滞学に基づくAGVの理論最大流量と合流タイミング制御（実機検証、ファブレベル最適化へ） |
| 2026 | [Trajectory-Initialized Neural Double Q-Routing for Large-Scale Overhead Hoist Transport Systems](https://arxiv.org/abs/2608.30512)<br>*arXiv:2608.30512*<br>[Learning-Assisted Congestion-Aware Route Scheduling for Semiconductor Fab Material Control Systems](https://arxiv.org/abs/2608.30520)<br>*arXiv:2608.30520* | OHT/MCS | 半導体FABのOHTルーティング（ニューラルQ）、MCSの混雑考慮ルート計画。ディスプレイAMHSへの転用候補 |

### 2.10 工程・FABレベルのスケジューリング、ディスパッチ、WIP制御（L4）

TFT-LCD（Array/CF/Cell/Module）を対象とする研究は台湾・韓国が中心で、文献数が最も多い領域。ボトルネックはArray（OLEDでも）のフォトリソ工程であることが多く、マスク・待ち時間制約を伴うスケジューリング問題として扱われている。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2018 | [A two-phase decoding genetic algorithm for TFT-LCD array photolithography stage scheduling problem with constrained waiting time](https://doi.org/10.1016/j.cie.2018.08.024)<br>Tzu-Yen Hong ほか / *Computers & Industrial Engineering* | Array/リソ | Array工程のボトルネックであるフォトリソ工程を、マスク可用性・待ち時間制約付きで2段階デコードGAによりスケジューリング（稼働率最大化） |
| 2025 | [Hybrid quantum annealing genetic algorithm with auxiliary resource dispatching for TFT-LCD array photolithography scheduling and an empirical study](https://doi.org/10.1016/j.cie.2025.110989)<br>Chia-An Chen ほか / *Computers & Industrial Engineering* | Array/リソ | 量子アニーリング＋GA＋補助資源（マスク等）ディスパッチによるフォトリソ・スケジューリング（実証研究） |
| 2020 | [A simulation-based dynamic scheduling and dispatching system with multi-criteria performance evaluation for Industry 3.5 and an empirical study for sustainable TFT-LCD array manufacturing](https://doi.org/10.1080/00207543.2020.1777342)<br>Tzu-Yen Hong ほか / *International Journal of Production Research* | Array/リソ | DESに基づく動的スケジューリング: ボトルネック（フォトリソ）はハイブリッドGAで容量損失最小化、非ボトルネックは最適ディスパッチ則を選択 |
| 2015–2018 | [Using Auxiliary Capacity Planning Strategy Genetic Algorithm for TFT-LCD photolithography scheduling to empower Industry 3.5](https://doi.org/10.1109/coase.2018.8560363)<br>Hsuan-An Kuo ほか / *IEEE International Conference on Automation Science and Engineering (CASE)*<br>[Capacity planning with ant colony optimization for TFT-LCD array manufacturing](https://doi.org/10.1007/s10845-016-1207-0)<br>James C. Chen ほか / *Journal of Intelligent Manufacturing*<br>[An exploratory study of virtual cell design for thin-film transistor–liquid crystal display (TFT-LCD) array manufacturing](https://doi.org/10.1007/s00170-015-7588-y)<br>Taho Yang ほか / *The International Journal of Advanced Manufacturing Technology* | Array | 補助容量計画GA、蟻コロニー最適化による能力計画、仮想セル設計 |
| 2024 | [32‐3: Heterogeneous Resource Constrained Reinforcement Learning Photolithography Scheduler with Heterogeneous Graph Attention Network](https://doi.org/10.1002/sdtp.17546)<br>Shuhui Qu ほか / *SID Symposium Digest of Technical Papers* | OLED/リソ | OLED量産のボトルネックであるフォトリソを、異種グラフアテンション＋Rainbow（深層強化学習）でスケジューリング |
| 2010 | [Real-time scheduling for reentrant hybrid flow shops: A decision tree based mechanism and its application to a TFT-LCD line](https://doi.org/10.1016/j.eswa.2010.08.139)<br>Hyun-Seon Choi ほか / *Expert Systems with Applications* | Array | 再入可能ハイブリッドフローショップで、決定木によりディスパッチ則をリアルタイム選択（シミュレーション負荷を回避） |
| 2010 | [Lean-pull strategy in a re-entrant manufacturing environment: a pilot study for TFT-LCD array manufacturing](https://doi.org/10.1080/00207540903567333)<br>Taho Yang ほか / *International Journal of Production Research* | Array/リーン | Array工程にリーン・プルを適用: **AMHSストッカ稼働率62.13%→18.49%、WIP 34.57%削減**、サイクルタイム短縮（追加投資なし） |
| 2011 | [A lean pull system design analysed by value stream mapping and multiple criteria decision-making method under demand uncertainty](https://doi.org/10.1080/0951192x.2010.551283)<br>Jiunn-Chenn Lu ほか / *International Journal of Computer Integrated Manufacturing* | リーン | VSM＋多基準意思決定によるプル方式設計: 平均サイクルタイム**15.4日→4.82日**（スループット維持） |
| 2010–2014 | [限制驅導式方法於TFT-LCD Array廠瓶頸機台排程應用](https://openalex.org/W2518305188)<br>黃國禎<br>[應用限制理論提升TFT-LCD Array 區產能-以某光電公司為例](https://openalex.org/W1572936344)<br>彭一帆 | Array/TOC | 制約理論（TOC）でArray廠のボトルネック装置スケジューリング・能力向上（台湾の学位論文） |
| 2010 | [TFT-LCD Fab에서의 설비 비부하 원인 분류 및 개선](https://openalex.org/W1951758136)<br>Byung Yong Jeong ほか / *대한산업공학회 추계학술대회 논문집* | Array | TFT-LCD Fabにおける**設備非負荷（アイドル）原因の分類と改善**（韓国IE学会） |
| 2011 | [Capacity improvement for color‐filter fabs through computer modeling and iterative simulation](https://doi.org/10.1889/jsid19.7.480)<br>James C. Chen ほか / *Journal of the Society for Information Display* | CF | 反復シミュレーションに基づく投入方策（ISR）: **アイドル時間60%超削減、スループット2%超向上** |
| 2011 | [P‐77: CONWIP for Order Release and WIP Control in Color Filter Fabs](https://doi.org/10.1889/1.3621103)<br>James C. Chen ほか / *SID Symposium Digest of Technical Papers* | CF | CONWIPによる投入・WIP制御でスループット向上、CT・WIP削減（AutoModシミュレーション） |
| 2013 | [Simulation‐based look‐ahead release planning for color filter fabs](https://doi.org/10.1002/jsid.138)<br>James C. Chen ほか / *Journal of the Society for Information Display* | CF | G6カラーフィルタFABのルックアヘッド投入計画（実データで検証、スループット誤差10%未満のモデル） |
| 2013–2015 | [Advanced planning and scheduling for TFT-LCD color filter fab with multiple lines](https://doi.org/10.1007/s00170-013-4757-8)<br>James C. Chen ほか / *The International Journal of Advanced Manufacturing Technology*<br>[Integration of simulation and neural network in forecasting the throughput for TFT-LCD colour filter fabs](https://doi.org/10.1080/0951192x.2015.1032356)<br>PoTsang B. Huang ほか / *International Journal of Computer Integrated Manufacturing* | CF | 複数ラインCF FABのAPS、シミュレーション＋NNによるスループット予測 |
| 2010 | [Simulation and scheduling implementation study of TFT-LCD Cell plants using Drum–Buffer–Rope system](https://doi.org/10.1016/j.eswa.2010.05.075)<br>Horng‐Huei Wu ほか / *Expert Systems with Applications* | Cell | Cell工程にDrum-Buffer-Rope（DBR）を適用（ドラム設計アルゴリズムのカスタマイズ） |
| 2006–2024 | [Lot release times and dispatching rule for a TFT-LCD cell process](https://doi.org/10.1016/j.rcim.2006.10.006)<br>J. Lin ほか / *Robotics and Computer-Integrated Manufacturing*<br>[Sustainable scheduling of TFT-LCD cell production: A hybrid dispatching rule and two-phase genetic algorithm](https://doi.org/10.1016/j.ijpe.2024.109412)<br>Hung-Kai Wang ほか / *International Journal of Production Economics* | Cell | Cell工程のロット投入時期とディスパッチ則、持続可能性を考慮したハイブリッドディスパッチ＋2段階GA |
| 2025 | [Cyclic reinforcement learning for generalization enhancement on T/C imbalance scheduling in TFT-LCD cell manufacturing](https://doi.org/10.1016/j.compchemeng.2025.109380)<br>Tzu-Yen Hong ほか / *Computers & Chemical Engineering* | Cell | TFT基板とCF基板の投入アンバランス（T/C imbalance）スケジューリングに巡回型強化学習で汎化性を向上 |
| 2009–2013 | [The liquid crystal injection scheduling problem (LCISP)](https://doi.org/10.1080/00207540903443261)<br>Yu Ting Tai ほか / *International Journal of Production Research*<br>[A fuzzy-based approach to the liquid crystal injection scheduling problem in a TFT-LCD fab](https://doi.org/10.1080/00207543.2013.810820)<br>Hao‐Cheng Liu ほか / *International Journal of Production Research*<br>[A machine setup model for TFT-LCD cell back-end process](https://doi.org/10.1109/ieem.2009.5373144)<br>Yung-Chia Chang ほか / *IEEE International Conference on Industrial Engineering and Engineering Management (IEEM)* | Cell | 液晶注入スケジューリング問題（LCISP）とファジー拡張、Cell後工程の段取りモデル |
| 2019–2025 | [Lot-sizing and scheduling in flat-panel display manufacturing process](https://doi.org/10.1016/j.omega.2019.02.005)<br>Youn‐Soo Lee ほか / *Omega*<br>[A branch-and-price algorithm for the parallel-line lot-sizing and scheduling problem in flat-panel display manufacturing process](https://doi.org/10.1016/j.omega.2025.103386)<br>Se‐Young Oh ほか / *Omega* | FPD全般 | 実FPD工程の段取り依存ロットサイジング＆スケジューリング（拡張定式化、並列ラインの分枝価格法） |
| 2024 | [A self-imitation learning approach for scheduling evaporation and encapsulation stages of OLED display manufacturing systems](https://doi.org/10.1016/j.rcim.2024.102917)<br>Donghun Lee ほか / *Robotics and Computer-Integrated Manufacturing* | OLED | OLEDの蒸着・封止工程のスケジューリングを**自己模倣学習**で最適化（RCIM 2024） |
| 2026 | [Digital Twin Simulation and Deep Reinforcement Learning-Based Product Input Sequencing Optimization in a Display FAB Line](https://doi.org/10.1007/978-3-032-38598-7_34)<br>Changha Lee ほか / *IFIP advances in information and communication technology* | ディスプレイFAB | ディスプレイFABラインの投入順序を**デジタルツイン＋深層強化学習**で最適化（2026） |
| 2024 | [A3C-based Scheduling Model Considering Production, Setup and Job Type Balance in LCD Manufacturing System](https://doi.org/10.7838/jsebs.2024.29.1.073)<br>Sungtae Lee ほか / *Han-guk jeonja georae hakoeji* | LCD | 設備ごとにローカルエージェントを置くA3C分散学習スケジューリング（段取り・ジョブ種バランス） |
| 2008–2017 | [Simulation based planning and scheduling system for TFT-LCD Fab](https://doi.org/10.1109/wsc.2008.4736330)<br>Bum C. Park ほか / *Winter Simulation Conference*<br>[An empirical study for smart production for TFT-LCD to empower Industry 3.5](https://doi.org/10.1080/02533839.2017.1372220)<br>Chen–Fu Chien ほか / *Journal of the Chinese Institute of Engineers* | FAB全般 | TFT-LCD Fabのシミュレーションベース計画・スケジューリングシステム、Industry 3.5（スマート生産）の実証 |
| 2014 | [Prediction Model on Delivery Time in Display FAB Using Survival Analysis](https://doi.org/10.7232/jkiie.2014.40.3.283)<br>Paul Han ほか / *Journal of Korean Institute of Industrial Engineers* | FAB全般 | 生存時間分析（AFTモデル）でディスプレイFABの納期を予測し、MSEを統計モデル比33.8%削減 |
| 2016 | [APPLYING LEAN SIX SIGMA TO REDUCE PRODUCTION CYCLE TIME: AN EMPIRICAL STUDY IN THE TFT-LCD INDUSTRY](https://doi.org/10.6220/joq.2016.23(4).02)<br>Hsiang-Chin Hung ほか | FAB全般 | リーン・シックスシグマでTFT-LCDの生産サイクルタイムを改善（効率82.33%→87.22%） |
| 2008 | [Development of Simulation System for Evaluating Performance of the Flat Display Manufacturing Line with Repetitive Process](https://doi.org/10.5859/kais.2008.17.4.301)<br>Kyung-Keun Lee ほか / *The Journal of Information Systems* | FAB全般 | 繰返し工程を持つFPDラインの性能評価シミュレーションシステム（繰返しで能力低下・リードタイム増） |

### 2.11 装置ログ・イベントログ解析、OEE、プロセスマイニング（横断）

「装置が実際にどこで時間を失っているか」をログから分解する取り組みで、本リポジトリのEログ解析に最も直結する（§4）。

| 年 | 文献 | 区分 | 取り組み・効果 |
|---|---|---|---|
| 2000 | [New event-based methodology to improve photolithography productivity](https://doi.org/10.1117/12.404851)<br>Simon Chang ほか / *Proceedings of SPIE, the International Society for Optical Engineering/Proceedings of SPIE* | イベントログ | **装置イベントログ**からツール動作時間・ステップを追跡し、生産性阻害要因を「工程/運用/装置」別に定量化するイベントベース手法（フォトリソ） |
| 2003 | [Equipment log analysis to improve photolithography cluster productivity](https://doi.org/10.1117/12.483754)<br>Holly H. Magoon ほか / *Proceedings of SPIE, the International Society for Optical Engineering/Proceedings of SPIE* | 装置ログ | 露光機＋コータ/デベロッパ連結のリソ・クラスタで、**装置ログ解析**により装置の実最高速度と生産性を改善 |
| 2004 | [Throughput analysis and productivity enhancement for CVD equipment](https://doi.org/10.1109/asmc.2004.1309533)<br>Joo-Pyo Hong ほか / *ASMC proceedings* | スループット解析 | CVD装置のスループット解析と生産性向上の方法論（事例付き） |
| 2014 | [Hidden equipment productivity opportunities](https://doi.org/10.1109/asmc.2014.6846990)<br>Jochen Kinauer ほか / *ASMC proceedings* | OEE | 300 mmサイトで**ウェハ単位OEE**を追跡し、隠れた装置生産性ロスを顕在化 |
| 2008 | [Generating Cycle Time-Throughput Curves using Effective Process Time based Aggregate Modeling](https://doi.org/10.1109/asmc.2008.4529038)<br>C. P. L. Veeger ほか / *ASMC proceedings* | EPT | 有効処理時間（EPT）に基づく集約モデルで、複数ステップ装置のCT–スループット曲線を高精度に生成 |
| 2002–2013 | [From overall equipment efficiency (OEE) to overall Fab effectiveness (OFE)](https://doi.org/10.1016/s1369-8001(03)00011-8)<br>Richard Oechsner ほか / *Materials Science in Semiconductor Processing*<br>[A Study on Standard for Semiconductor Equipment Performance Tracking Technology](https://openalex.org/W2934118032)<br>YouJinPark ほか / *Journal of The Korean Institute of Plant Engineering* | OEE/標準 | OEEからOFE（ファブ全体効率）へ、半導体装置性能トラッキング標準（SEMI E116系）の研究 |
| 2018 | [Unveil the Black Box for Performance Efficiency of OEE for Semiconductor Wafer Fabrication](https://doi.org/10.1109/issm.2018.8651146)<br>Chih-Min Yu ほか / *IEEE International Symposium on Semiconductor Manufacturing conference proceedings* | OEE | NNでOEEの性能効率ロス要因を解明し、性能効率を91.23%→94.03%に改善 |
| 2008 | [TFT-LCD Cell製程OEE應用之研究](https://doi.org/10.6843/nthu.2008.00382)<br>蔡耀棟 ほか | OEE | TFT-LCD Cell工程へのOEE適用研究（台湾・学位論文） |
| 2024 | [Bottleneck Mining: A data-driven bottleneck identification method via process mining in manufacturing systems](https://doi.org/10.1109/case59546.2024.10711833)<br>Zonghang Fang ほか / *IEEE International Conference on Automation Science and Engineering (CASE)* | プロセスマイニング | **Bottleneck Mining**: プロセスマイニングで感度に基づく定義に沿ったスループット・ボトルネックを同定 |
| 2025 | [Manufacturing process analysis framework for process mining: case study of fully automated factory applications](https://doi.org/10.1007/s00170-025-15029-5)<br>Yongho Lee ほか / *The International Journal of Advanced Manufacturing Technology* | プロセスマイニング | 全自動工場テストベッドでのプロセスマイニング分析フレームワークと改善提案 |
| 2022 | [A digital twin based framework for detection, diagnosis, and improvement of throughput bottlenecks](https://doi.org/10.1016/j.jmsy.2022.11.016)<br>Mahesh Kumbhar ほか / *Journal of Manufacturing Systems* | デジタルツイン | デジタルツインによるスループット・ボトルネックの検出・診断・改善 |
| 2023–2024 | [Detecting abnormal behavior of automatic test equipment using autoencoder with event log data](https://doi.org/10.1016/j.cie.2023.109547)<br>Young-Mok Bae ほか / *Computers & Industrial Engineering*<br>[Predictive Analysis and Root Cause Identification of Equipment Failures Using Event Log Patterns: A Focus on EUV/DUV Equipment](https://doi.org/10.1109/asmc61125.2024.10545492)<br>Wanwook Ki ほか / *ASMC proceedings* | イベントログ | 自動試験装置のイベントログからオートエンコーダで異常検知、イベントログパターンからの装置故障予測・根本原因分析 |
| 2007 | [製造現場が求める半導体・FPD搬送の要件 デュラシステムズの装置データ監視解析ツール 半導体製造装置の詳細データを可視化 最適な状態でラインを運用し生産性向上を目指す](https://openalex.org/W2759199468)<br>政男 石井 / *Semiconductor FPD World* | 装置データ | デュラシステムズの装置データ監視解析ツール: 半導体製造装置の詳細データを可視化し最適運用で生産性向上（業界誌） |

### 2.12 産業界・ベンダー情報（許可ドメイン内のWeb検索で得たもの）

| 出典 | 内容 | 確認状況 |
|---|---|---|
| [安川電機 MOTOMAN-CDL3000D ニュースリリース](https://www.yaskawa.co.jp/newsrelease/product/8935) | G10基板用。タクト37.4秒（同時入替えを含む想定パターン）、専用台車不要、立上げ期間1/2以下。2007年10月時点でFPD向けクリーンロボット累計約12,000台 | 原文確認済 |
| [オムロン 制振制御ライブラリ](https://www.fa.omron.co.jp/product/automation-systems/machine-automation-controllers/software/sysmac-library/15vibration-suppression/index.html) / [「タクトタイム短縮」動画一覧](https://www.fa.omron.co.jp/video/d/%E3%82%BF%E3%82%AF%E3%83%88%E3%82%BF%E3%82%A4%E3%83%A0%E7%9F%AD%E7%B8%AE/) | FPDストッカ台車で搬送時間2.6秒短縮。そのほか半導体チップハンドラの搬送時間1/5、検査装置の検査時間80秒短縮、ガラス板搬送のずれ抑制の動画 | 検索要約のみ（原文到達不可） |
| [OMRON TECHNICS vol.55: CT型X線検査の視野間連続移動](https://www.omron.com/global/en/technology/omrontechnics/vol55/009.html) | 停止しない（stop-free）撮像で視野間移動時間 約40%、旋回時間 約30%短縮（検査装置一般の類例） | 検索要約のみ |
| [Siemens: Plant Simulation によるライン制御事例](https://resources.sw.siemens.com/lt-LT/case-study-siemens-manufacturing-karlsruhe/) / [Opcenter Execution Semiconductor](https://www.siemens.com/en-us/products/opcenter/execution/semiconductor/) | 手作業と自動工程の待ちのないラインバランシング。ディスパッチ則・ロット優先度を現場投入前にシミュレーションで検証 | 検索要約のみ |
| [NVIDIA: Pegatron（PEGAVERSE）](https://www.nvidia.com/en-us/case-studies/pegatron-scales-factory-operations-with-visual-ai-digital-twins/) / [電子機器メーカーの Omniverse 採用](https://nvidianews.nvidia.com/news/robotic-factories-industrial-digitalization-electronic-makers-ai-omniverse) | ライン構築前にデジタルツインでサイクルタイム推定・ボトルネック予測。Wistronは工場立上げ期間を半減、エンドツーエンドのサイクルタイム50%短縮と主張（ベンダー発表） | 検索要約のみ |
| [Simul8: Keysight のデジタルツイン](https://www.simul8.com/case-studies/keysight-increases-ROI-with-digital-twin) | 半導体FABでフォトリソをボトルネックと特定し、装置投資のROIを改善 | 検索要約のみ |
| [Beckhoff XTS: 並列検査でスループット最大化](https://www.beckhoff.com/en-us/company/news/xts-enables-parallel-inspection-processes-for-maximum-throughput-with-a-minimized-footprint.html) | 独立可動子のリニア搬送で遅い工程を並列化し、平均サイクル1.9秒（金属部品の類例。装置内搬送の並列化の参考） | 検索要約のみ |
| [Quality Magazine: ウェハ検査のスループット](https://www.qualitymag.com/articles/99176-maximizing-throughput-minimizing-defects-advanced-vision-technology-for-efficient-wafer-inspection) | FPDではゼロ欠陥方針のためAOIが必須で、検査頻度・精度の向上と総検査時間短縮の両立が課題 | 検索要約のみ |

---

## 3. 横断整理：効く打ち手の分類

| 打ち手 | 何の時間を削るか | 代表事例（本書の節） |
|---|---|---|
| 整定待ちの除去（制振・軌道・剛性） | 停止後の振動収束待ち、低速域 | オムロン制振FB、非対称軌道、FE構造最適化（2.1） |
| 同時入替え（スワップ）・多アーム | 搬出→搬入の間のロボット往復 | 安川CDL3000Dのダブルアーム、デュアルグリッパ理論、双腕クラスタツール（2.1, 2.4） |
| 並列化・冗長化 | 律速工程の処理時間 | 冗長チャンバ、マルチヘッド・レビュー、AOIの並列計算（2.4, 2.7） |
| バッファ・非同期化 | ばらつきによる待ち・衝突 | 衝突確率とバッファ配置、検査装置のバッファ機能（2.3） |
| 非処理時間の短縮 | 排気・ベント・アライメント・段取り | 高速ロードロック、ロボット単体でのアライメント、段取り改善（2.5, 2.1, 2.8） |
| プロセスの高速化 | 処理時間そのもの | ベルト/面/リニアノズル蒸発源、ODF、空間ALD、エアナイフ（2.6） |
| 動作順序の最適化 | ロボットの空き・待ち | クラスタツールの周期/非周期スケジュール、デッドロック回避（2.4） |
| ボトルネック管理（TOC/DBR） | ボトルネックの稼働ロス | フォトリソのスケジューリング、DBR（2.10） |
| WIP制御（CONWIP・プル） | 待ち行列（FAB CT） | CT 15.4→4.82日、WIP −34.57%、アイドル −60%超（2.10） |
| 学習型の制御・スケジューリング | 規則設計の限界による損失 | 搬送ロボットのRL、OLED自己模倣学習、GNN+RL、デジタルツイン+RL（2.9, 2.10） |
| ログに基づく損失の可視化 | 隠れロス全般 | イベントログ解析、ウェハ単位OEE、EPT、プロセスマイニング（2.11） |

---

## 4. 本リポジトリ（Eログ）への示唆

`samples/log.md` によると、Eログの列は「タイムスタンプ、ユニット番号、ポジション番号、イベント名（動作種別、From、To）」。上記の先行研究を踏まえると、次の順で分析を積み上げるのが効率的と考える（ログの詳細仕様は未確認のため、一般論としての提案）。

1. **基板（ワーク）トレースの再構成**: From→To の連鎖から基板ごとの経路を復元し、ユニット・ポジションごとの「処理／搬送／待ち」時間に分解する（イベントベース手法 2.11 の基本形）。
2. **装置状態の時系列化とロスの分解**: 各ユニットを処理中・搬送待ち（starved）・払出し待ち（blocked）・停止に分類する。理論タクト（律速ユニットの処理時間とロボット搬送負荷の大きい方。クラスタツール理論でいう process-bound / transport-bound）との差をロスツリー化する。EPT（2.11）を使うと、外乱を含めた実効処理時間を1つの指標にまとめられる。
3. **ボトルネックの同定**: 稼働率・アクティブ期間に基づく方法、またはプロセスマイニング（Bottleneck Mining）で、時間帯によって移るボトルネックも捉える。
4. **搬送ロボットの動作分析**: 動作種別ごとの所要時間分布を作り、外れ値（リトライ、整定待ち）や、スワップ（同時入替え）が成立している割合を調べる。2.1 の制振・軌道改善の効果見積もりに使える。
5. **ばらつきの影響評価**: ユニット処理時間の分布（アーラン分布など）を当てはめ、追いつき（衝突）確率やバッファの要否を評価する（2.3）。
6. **What-if と最適化**: ログから値を決めた離散事象シミュレーション／時間付きペトリネットで、搬送順序・ディスパッチ則・バッファ数を比較する。さらに MIP/CP（2.4）や強化学習（2.9, 2.10）で最適な順序を探索する。

---

## 5. 調査の限界と、範囲を広げる場合の候補

- **到達できなかった情報源**:
  - `www.jstage.jst.go.jp` と `cir.nii.ac.jp` は名前解決・接続ともに不可。日本語論文は OpenAlex/CiNii 由来の書誌・抄録のみ。
  - 主要出版社（ScienceDirect、Wiley、T&F、ACM、INFORMS、MDPI）は自動アクセスに 403。
  - `www.siemens.com`、`www.keyence.co.jp`、`www.kuka.com`、`www.mitsubishielectric.co.jp`、`www.fa.omron.co.jp` などは、許可リストが `siemens.com` のような裸ドメインの完全一致のため接続不可。これらの記述は Web 検索結果の要約に基づき、「原文未確認」と明記した。
  - Webフェッチツール経由でも同じく接続拒否だった。
- **本文の確認**: 学術文献の大半は抄録レベルの要約。数値は抄録に明記されたものだけを転記した。
- **特許**: 装置メーカーのタクト短縮ノウハウ（基板の入替えシーケンス、バッファ制御など）は特許に多いが、特許DB（Google Patents、J-PlatPat 等）は許可リスト外のため未調査。
- **範囲を広げる場合の許可候補**: `www.jstage.jst.go.jp`、`cir.nii.ac.jp`、`patents.google.com`（または `www.j-platpat.inpit.go.jp`）、各社の `www.` サブドメイン、SID の Digest（`sid.onlinelibrary.wiley.com`）。

---

## 付録A. 調査方法

- **OpenAlex API**（`api.openalex.org`）: キーワード検索と、タイトル・抄録限定のブール検索を80超のクエリを実行し、約1,250件を収集。例:
  - `("TFT-LCD" OR "flat panel display" OR …) AND ("cycle time" OR "tact time" OR "takt time")`
  - クラスタツール、ロードロック、搬送ロボット、AMHS、OLED蒸着、検査、プロセスマイニングなど
  - 日本語クエリ（タクト、ガラス基板 搬送 等）
- **arXiv API**（`export.arxiv.org`）、**Semantic Scholar API**（抄録の補完。レート制限あり）、**KAKEN**（`kaken.nii.ac.jp`）、**メーカーサイト**（`www.yaskawa.co.jp`）を直接参照。
- **Web検索**: `allowed_domains` を DOMAINS.md 内のドメインに限定して実行。
- 同梱ファイル:
  - `candidates.csv`: ディスプレイ×生産性、および装置スループット関連として機械抽出した候補一覧（未精査。`in_report=yes` が本書の収録分）
  - `tools/`: 再検索用のスクリプト
