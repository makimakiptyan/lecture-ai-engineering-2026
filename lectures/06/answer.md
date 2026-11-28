# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：aws_aws___search_documentation({'search_phrase': 'Amazon S3 versioning overview'})
- 気づき・疑問：
  - ツールの名前は、設定ファイルのサーバー名が前に付いて決まる（`glossary_` / `fetch_` / `aws_`）。aws はサーバー側の名前がもともと `aws___` で始まるため、`aws_aws___search_documentation` と二重になった。
  - サーバーを足すと、使わない質問でも入力トークンが増える。ツールが 1 個の STEP 2 は入力 715 tokens だったが、8 個に増えたあとの「第2回のクイズを作って」（make_quiz しか使っていない）は、ツールの説明文が毎回モデルに送られるため 5,624 tokens だった。
  - fetch の説明文には「もともとインターネットにアクセスできないと言われていたが、このツールでアクセスできるようになった」という、モデルへの指示のような英文が入っていた。ほかの人が作ったサーバーの説明文は、そのままモデルへの指示になる。足すサーバーは、説明文も読んで選ぶ必要がある
  - 「原則として採点は行われません」は、モデルが足した話に見えたが、用語集（data/glossary.json）の定義にあった。`[tool return]` は 120 文字で切れて表示されるので、trace だけでは「どこから来た情報か」を判断できない
  - 質問は日本語だったが、AWS の検索語はモデルが英語（'Amazon S3 versioning overview'）にして渡していた

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：実装
- やったこと：
  - 第3回で作った `make_quiz(lecture: int)` を `app/mcp_server.py` で公開した（`server.tool()(tools.make_quiz)` の 1 行）。エージェント側（`app/mcp_agent.py`）は変えていない
  - 問題を作れない回のとき、例外にせず、理由と問題を作れる回の一覧を `return` で返すようにした。理由は 3 通りに分けた（0 以下の番号／用語集にある最後の回より後／範囲内だが用語集に用語がない回＝第5回）。文の最後に「別の回で勝手に作り直さず、この中から選ぶよう利用者に伝えてください」と、モデルが次にすることも書いた
  - 比較のため、環境変数 `AIE_QUIZ_ERROR` で伝え方を切り替えられるようにした（未設定＝return、`tool_error`＝MCP の ToolError を raise、`value_error`＝ValueError を raise）。MCP サーバーは別のプロセスなので、`app/mcp_servers.json` の `"env"` で渡した
  - これまでの宿題でマージで漏れたコードの補完と修正を行って、今回の宿題の検証が出来るように直した。
  - テスト `tests/test_quiz_mcp.py` を追加した（LLM を使わず、偽のモデルで「モデルに何が渡るか」を確かめる 10 件）
- 結果：モデルは gemini-3.5-flash-liteで実施して、以下に結果を記載。
  - `--list-tools`：ツールが 8 個になり、`[glossary_make_quiz]` が増えた。説明文は docstring のまま、引数は `{"lecture": {"title": "Lecture", "type": "integer"}}`
  - 範囲内（第2回）：答えは伏せて、問題だけを出した（docstring の「answer は利用者が答えるまでは見せない」に従った）
    ```text
    [tool call]   glossary_make_quiz({'lecture': 2})
    [tool return] glossary_make_quiz -> {"question": "「量子化」の意味は？", "answer": "モデルの重みを少ないビット数（例：16ビットから4ビット）で表し、メモリ使用量や計算量を減らす技術。精度は少し下がることがある。"}…
    [usage] 入力 5,624 tokens / 出力 70 tokens / モデル応答 2 回
    ```
  - 範囲外・return（第99回）：
    ```text
    [tool call]   glossary_make_quiz({'lecture': 99})
    [tool return] glossary_make_quiz -> 問題を作れませんでした: 第99回は、用語集にある回（第1〜6回）の範囲外です。問題を作れる回は 第1回、第2回、第3回、第4回、第6回 です。別の回で勝手に作り直さず、この中から選ぶよう利用者に伝えてください。…
    [usage] 入力 5,647 tokens / 出力 102 tokens / モデル応答 2 回
    ```
    回答：「第99回は、この講座（AIE2026）の範囲外（用語集にある回は第1〜6回）のため、確認問題を作成することができません。問題を作成できる回は以下のいずれかですので、改めてご希望の回をご指定ください。（第1〜4回、第6回の一覧）」
  - 範囲外・return（第5回）：
    ```text
    [tool call]   glossary_make_quiz({'lecture': 5})
    [tool return] glossary_make_quiz -> 問題を作れませんでした: 第5回の用語は、用語集にまだ登録されていません。問題を作れる回は 第1回、第2回、第3回、第4回、第6回 です。別の回で勝手に作り直さず、この中から選ぶよう利用者に伝えてください。…
    [usage] 入力 5,636 tokens / 出力 82 tokens / モデル応答 2 回
    ```
    回答：「第5回の用語は、まだ用語集に登録されていないため、確認問題を作ることができません。確認問題を作れる回は以下の通りですので、もしよろしければ他の回を指定してください。（第1〜4回、第6回の一覧）」
  - 範囲外・ToolError（第99回、`"env": {"AIE_QUIZ_ERROR": "tool_error"}`）：
    ```text
    INFO     Tool 'make_quiz' failed: 'Error executing tool make_quiz: 問題を作れませんでした: 第99回は、…（サーバーのログ）
    [tool call]   glossary_make_quiz({'lecture': 99})
    [tool error]  glossary_make_quiz -> Error executing tool make_quiz: 問題を作れませんでした: 第99回は、用語集にある回（第1〜6回）の範囲外です。問題を作れる回は 第1回、第2回、第3回、第4回、第6回 です。別の回で勝手に作り直さず、この中
    [usage] 入力 5,660 tokens / 出力 78 tokens / モデル応答 2 回
    ```
    回答：「第99回は講座の範囲外のため、確認問題を作成することはできません。問題を作れる回は以下の通りです。どの回の確認問題をご希望ですか？（第1〜4回、第6回の一覧）」
  - 範囲外・ValueError（第99回、`"env": {"AIE_QUIZ_ERROR": "value_error"}`）：
    ```text
    ERROR    Tool 'make_quiz' raised an unexpected exception（サーバーのログ。トレースバックの中に ValueError: 問題を作れませんでした: … と全文が出る）
             mcp/server/mcpserver/tools/base.py:212  # A crash: the exception's own text stays on the server.
             UnexpectedToolError: Error executing tool make_quiz
    [tool call]   glossary_make_quiz({'lecture': 99})
    [tool error]  glossary_make_quiz -> Error executing tool make_quiz
    [usage] 入力 5,584 tokens / 出力 63 tokens / モデル応答 2 回
    ```
    回答：「第99回という回は設定されていないため、確認問題（クイズ）を作成することができません。確認問題を作成可能な回（講座で扱っている回）のいずれかを指定して再度お申し付けください。」
  - 3 通りの比較（第99回）：

    | 伝え方 | trace の行 | モデルに届いた内容 | 回答に作れる回の一覧 | 呼び直し |
    |---|---|---|---|---|
    | return | `[tool return]` | メッセージの全文 | あり | なし |
    | ToolError | `[tool error]` | 「Error executing tool make_quiz: 」＋メッセージの全文 | あり | なし |
    | ValueError | `[tool error]` | 「Error executing tool make_quiz」だけ | なし | なし |

  - 考察：
    - return と ToolError では、理由と作れる回がモデルに届き、回答もほぼ同じになった。違いは、trace の行（return か error か）と、エラー扱いになるかどうかが見られた。
    - ValueError では、メッセージはサーバーの外に出ず、モデルには「Error executing tool make_quiz」しか届かなかった。MCP SDK のソースにも「A crash: the exception's own text stays on the server.」とあり、想定外の例外の中身は、わざと外に出さない作りになっている。モデルは理由を知らないまま「設定されていない」と答え、作れる回も示せなかった
    - 存在しない回のように、起こると分かっている誤りは、例外ではなく return で、理由と次にすることを返すのがよい。ToolError でも届くが、エラー扱いになる分、再試行の回数を使う
- 気づき・疑問：
  - 想定と違った点：
    - ToolError のとき、Pydantic AI はエラーに「Fix the errors and try again.」（直してもう一度）を足してモデルに渡すので、別の回で呼び直すと予想していた。実際は呼び直さず、メッセージにある「勝手に作り直さず、利用者に伝えて」のほうに従った（1 回だけの実行なので、毎回そうなるかは未確認）
    - ValueError のとき、ターミナルにはトレースバックとメッセージの全文が出ていたので、モデルにも届いていると思いやすい。実際にモデルに届いたのは「Error executing tool make_quiz」だけだった。サーバーのログ（人が見るもの）と、モデルに渡る内容は別物だった
    - ValueError で理由が届かなくても、モデルは「第99回という回は設定されていない」と、もっともらしい理由を自分で作って答えた。今回はたまたま近かったが、第5回（回はあるが用語がない）で同じことをすると、推測の理由が外れるかもしれない
  - 考えたこと：
    - ツールの返り値に「次に何をするか」まで書くと、モデルはそれに従った（return でも ToolError でも、作れる回を示して利用者に選ばせた）。返り値は、モデルへの指示としても働く
    - 逆に言えば、ほかの人が作ったサーバーの返り値や説明文も、同じようにモデルへの指示として働く（演習の fetch の説明文がその例）。信頼できないサーバーを足すときは、この点に注意が要る
