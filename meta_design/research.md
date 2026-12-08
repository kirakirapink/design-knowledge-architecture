# Research foundations and limits
2026-12-08 初期文献レビュー。公開本文の関連節を確認した資料と抄録のみの資料を区別する。以下の設計提案は論文そのものの実装や収束保証ではない。

| 文献 | 確認範囲と知見 | 本システムへの写像・限界 |
|---|---|---|
| Russell & Wefald (1991), Principles of Metareasoning, Artificial Intelligence 49. https://doi.org/10.1016/0004-3702(91)90015-C | 出版社抄録と著者らの同名先行会議稿の冒頭を確認。計算の意思決定上の価値を評価する。 | 次の解析・探索を行為として扱う。1991年版全文は未確認。 |
| Hay, Russell, Tolpin & Shimony (2012), Selecting Computations: Theory and Applications. https://people.eecs.berkeley.edu/~russell/papers/uai12-meta.pdf | Sec. 2–4、定義3・6、定理4・5。メタレベルMDP、計算費用、1ステップ近似の早期停止問題。 | 終了時の最良の意思決定価値と追加計算費用を比較する。未知の定式化への一般的収束保証ではない。実装の value は外部推定値で未校正。 |
| Dorst & Cross (2001), Creativity in the design process: co-evolution of problem–solution. https://oro.open.ac.uk/3278/1/Creativity_-_coevolution.pdf | Sec. 3–4。経験ある設計者9人のプロトコル研究、問題空間と解空間の相互更新。 | 定式化を版管理し、候補解から得た反例・発見を新問題に戻す。記述的研究で切替の数値閾値は与えない。 |
| Kennedy & O'Hagan (2001), Bayesian Calibration of Computer Models. https://www.asc.ohio-state.edu/statistics/comp_exp/jour.club/kennedy01.pdf | Sec. 1–2。パラメータ不確実性とモデル不適合、観測誤差を区別。 | モデル検証契約で誤差源を分ける。校正でモデルの正しさが保証されるわけではない。 |
| Alexandrov et al. (1998), A trust-region framework for managing the use of approximation models in optimization. https://www.cs.wm.edu/~va/research/adlt.pdf | Sec. 2–3, eq. 2.4、適用条件。高忠実度の固定目的に対する実際の改善と近似予測の比で領域を制御。 | 予測改善が正の場合にのみ比を用いる。代理目的と上位要求を比べる一般的な閾値ではない。収束定理は論文の仮定下に限定。 |
| Goulet & Smith (2013), Structural identification with systematic errors and unknown uncertainty dependencies. https://publications.polymtl.ca/2883/1/2013_Goulet_Structural_identification_with_systematic_errors.pdf | Sec. 3、式8。誤差の許容域とモデル候補の棄却。 | 測定誤差・モデル誤差の範囲と候補集合を明示。有限サンプル全棄却は探索した候補集合の反証であり、連続モデル全体の証明ではない。 |

## 実装上の数式
共通効用を U、現在の情報を s、次の情報取得行為を a とする。一段階近似では VOC(a)=E[max_d E(U(d)|s,outcome(a))|s]-max_d E(U(d)|s)-cost(a)。候補を採用できない場合には保留・未解決も意思決定に含める。探索や定式化変更は、情報取得だけでなく利用可能な候補集合を変えるため、この式をそのまま適用した厳密な保証はない。行動後の候補集合・再検証費用を含むモデル化が必要。

Trust-region比 rho = actual improvement / predicted improvement は同じ目的・単位の比較のみ。予測改善が非正またはゼロに近い場合は未定義として扱う。異なる目的の乖離は独立評価に基づく別の信号として記録。

判断が難しい理由：効用の分布や観測の価値自体が未知であり、メタ推論にも費用がある。価値推定の校正、予算、独立検証、比較実験が必要。固定回数だけを切替根拠にしないが、上限としては有効。
