# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

# 第7回 解答

## 演習

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック：

```text
# aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`（約 4 分）
- STEP 4 の `cloudfront_distribution_id`：`E2C0WUK2GCIYFH`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`（`x-amzn-errortype: UnauthorizedException`）
- STEP 5 の Lambda のログ（画面から `Hello` を 1 回送った分）：

```text
2026-12-05T08:01:10.654000+00:00 2026/12/05/[$LATEST]f4c2f025cbd94442826da8de4d75eeb9 Using model: us.amazon.nova-lite-v1:0
2026-12-05T08:01:11.786000+00:00 2026/12/05/[$LATEST]f4c2f025cbd94442826da8de4d75eeb9 Bedrock response: {"output": {"message": {"content": [{"text": "Hello! How can I assist you today? If you have any questions or need information on a specific topic, feel free to let me know. Whether it's about science, technology, history, or something else, I'm here to help. If you're looking for recommendations or advice, I can provide that as well. Just let me know what you need!"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 1, "outputTokens": 77, "totalTokens": 78, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-05T08:01:11.795000+00:00 2026/12/05/[$LATEST]f4c2f025cbd94442826da8de4d75eeb9 REPORT RequestId: 2d980a06-8394-4ad6-9937-bbc218ab5611    Duration: 2914.76 ms    Billed Duration: 3280 ms Memory Size: 128 MB     Max Memory Used: 90 MB  Init Duration: 365.11 ms
```

- 気づき・疑問：
  - トークンなしの `curl` の応答に `x-cache: Error from cloudfront`・`via: …（CloudFront）` が付いていた。CloudFront は画面の配信用だと思っていたが、API Gateway の URL を直接呼んでも CloudFront を通っている。REST API の既定の「エッジ最適化」のエンドポイントが、AWS 側の CloudFront を使うためだと考えた（疑問：画面用の CloudFront と API 用の CloudFront は別物で、キャッシュの設定も別なのか）。
  - 401 はログイン確認（Cognito）の段階で返り、同じ時刻の Lambda のログは無かった。ログインしていない呼び出しは Lambda の料金も Bedrock の料金も発生しない。
  - `Billed Duration`（3280 ms）は `Duration`（2914.76 ms）＋ `Init Duration`（365.11 ms）にほぼ等しく、コールドスタートの時間も課金に入っていた。

## 宿題

- どこまで進んだか：基礎 / 実装 / 発展1 / 発展2（2-1・2-2）
- やったこと：
  - 基礎：画面からの 1 回の質問をログで確かめ、公開範囲（画面・API・サインアップ）、構成（`terraform state list` を役割で分類）、月額の試算をまとめた。
  - 実装：`simplechat/lambda/index.py` にシステムプロンプトを足し、同じ質問 3 回の前後を比べて、元に戻した。
  - 発展1：接続先を Gemini API（`gemini-3.5-flash-lite`）に付け替えた。キーは Secrets Manager に置き、Terraform からは ARN だけを参照した。動作を確かめてから Bedrock に戻した。
  - 発展2：2-1 では Lambda のエイリアスを経由する構成にし、Green（nova-micro）を 10% だけ流してから全体を切り替え、時間を測って切り戻した。Terraform を通さずに戻したときのずれも見た。2-2 では AI（Claude Code）に Green（`maxTokens` 16）のデプロイ・カナリア確認・判断をさせ、自分は 3 か所で承認した。結果は切り戻し。
- 基礎の記録：
  - 動作：
    - ログの時刻：2026-12-05 08:01:10 UTC（JST 17:01）、画面から `Hello` を 1 回。
    - `Using model: us.amazon.nova-lite-v1:0`。`usage` は `inputTokens` 1・`outputTokens` 77（`stopReason`：`end_turn`）。
    - `REPORT`：`Duration` 2914.76 ms（Billed 3280 ms）、`Init Duration` 365.11 ms（デプロイ後の最初の呼び出しなのでコールドスタート）、`Max Memory Used` 90 MB（128 MB のうち）。
    - 共有の Bedrock には切り替わっていない。STEP 1 の `aws bedrock-runtime converse` が文章を返し（自分のアカウントの Bedrock が使えた）、ログを `?Switching` を含めて絞り込んでも `Switching` の行は出なかった。
  - 公開範囲：
    - 画面：URL を知っていれば誰でもログイン画面を開ける（シークレットウィンドウで確認、2026-12-05 17:00 ごろ JST）。画面に「Create Account」（サインアップ）はない。
    - ログイン：ログインできるのは `allowed_emails` に入れた自分のアドレス（1 件）だけ。Cognito の `AllowAdminCreateUserOnly` は `true` で、管理者しか利用者を作れない。ほかのアドレスでのログインは試していない。
    - API：トークンなしの `curl` は `HTTP/2 401`（`UnauthorizedException`）。同じ時刻の Lambda のログはないので、API Gateway のオーソライザーで止まり、Lambda は呼ばれていない。
  - 構成（`terraform state list` の 36 個。`data.` の行は数えない。E3 の `36 to add` と一致）：

    | 役割 | リソース | 数 |
    |---|---|---|
    | 画面の配信（CDN） | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website`（CloudFront だけが S3 を読めるようにする） | 2 |
    | 画面ファイルの保存 | `aws_s3_bucket.website`、`aws_s3_bucket_policy.website`、`aws_s3_bucket_public_access_block.website`、`aws_s3_bucket_cors_configuration.website`、`aws_s3_object.index_html`、`aws_s3_object.config_js`、`aws_s3_object.frontend`（JS・CSS の 2 件） | 8 |
    | 利用者の認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]` | 3 |
    | API の入口 | `aws_api_gateway_rest_api.chatbot`、`…_authorizer.cognito`、`…_resource.chat`、`…_method`（POST＋OPTIONS 2）、`…_integration`（POST＋OPTIONS 2）、`…_method_response`（OPTIONS 2）、`…_integration_response`（OPTIONS 2）、`…_gateway_response.cors`（4XX・5XX）、`…_deployment.chatbot`、`…_stage.prod` | 17 |
    | アプリの処理 | `aws_lambda_function.chat`、`aws_iam_role.chat_lambda`、`aws_iam_role_policy_attachment.chat_lambda_basic`、`aws_lambda_permission.api_gateway` | 4 |
    | 回答の生成 | `aws_iam_role_policy.chat_lambda_bedrock`（`bedrock:InvokeModel` などの権限）。Bedrock 自体はリソースを作らず、Lambda の環境変数 `MODEL_ID` で指定する | 1 |
    | ログ | `aws_cloudwatch_log_group.chat_lambda` | 1 |

  - 月額試算：
    - 前提：100 人 × 1 日 10 回 × 20 日 ＝ 月 20,000 回（problem.md の例）。単価は Amazon Nova Lite、US East（N. Virginia）、オンデマンドで入力 $0.06・出力 $0.24（100 万トークンあたり、2026-12-05 に料金ページで確認）。このアプリは us-east-1 で `us.` の推論プロファイルを使うので米国の単価を使った（参考：東京は入力 $0.072・出力 $0.288 で 1.2 倍）。
    - 式：質問数 ×（入力トークン × 入力単価 ＋ 出力トークン × 出力単価）÷ 100 万
    - トークン数はすべてログの `usage` の実測値：

      | ケース | 入力 | 出力 | 推論の月額 |
      |---|---|---|---|
      | ① `Hello`（STEP 5） | 1 | 77 | 20,000 ×（1 × 0.06 ＋ 77 × 0.24）÷ 100 万 ＝ **約 $0.37** |
      | ② 長い質問・指示なし（実装の変更前） | 13 | 512（上限で切れた） | 20,000 ×（13 × 0.06 ＋ 512 × 0.24）÷ 100 万 ＝ **約 $2.47** |
      | ③ 長い質問・指示あり（実装の変更後） | 36 | 62（3 回の平均） | 20,000 ×（36 × 0.06 ＋ 62 × 0.24）÷ 100 万 ＝ **約 $0.34** |
      | 参考：資料 p.91 の例 | 2,000 | 500 | $4.80 |

    - 推論以外にかかるもの（無料枠を引く前）：Lambda（128 MB × 実行時間〔Billed Duration、STEP 5 では 1 回 3.28 秒〕とリクエスト数）、API Gateway（リクエスト数）、CloudFront（転送量・リクエスト数）、S3（保存量・リクエスト数）、CloudWatch Logs（ログの取り込み量・保存量）、Cognito（月のアクティブ利用者数）、発展1 では Secrets Manager（シークレット 1 件の月額と API 呼び出し）。単価は確かめていない。
    - 会話の続き：すべて履歴なしの 1 回目の質問で測った。Lambda は会話の履歴を毎回 Bedrock に送るので、会話が続くと入力トークンが増える。上の金額は下限の目安。
- AI ツールを使った箇所と、自分で確かめた範囲：
  - AIが作ったもの：作業の方法、実装・発展1・発展2のコード、ログの集計方法、記録用のシェル関数。
  - 自分で行ったこと：Codespaces でのすべてのコマンドの実行、plan を読んで apply するかの判断、画面での確認、ログの確認、2-1 の切り替え・切り戻しの判断、2-2 の 3 回の承認。
  - 2-2 で AI に行わせたこと：下の「発展2 の記録」の 2-2 に書いた。
- 気づき・疑問：
  - 構成の 36 個のうち 17 個が API Gateway で、画面と処理（Lambda）よりずっと多い。エンドポイントは `/chat` の POST 1 つだけなのに、ブラウザーからの呼び出しに必要な CORS の下準備（OPTIONS のメソッド・応答）が `root` と `chat` の 2 か所分あるためだった。
  - 月額は出力トークンでほぼ決まる。① と ③ はほぼ同じ金額だが、② は約 7 倍だった。入力は推定から実測に置き換えても（15 → 13、40 → 36）金額はほとんど変わらなかった。
  - ① の `Hello` は入力が 1 トークンしかなく、実際の使い方より安く出すぎる。料金を見積もるときは、実際に使う質問で測るほうがよいと思った。
  - 疑問：会話の履歴（最大 20 件）を毎回送ると、10 往復目の入力はどれくらいになるか。月額の見積もりに履歴の分をどう入れるのが普通なのか。

### 実装 の記録

- 変更したところと理由：
  - `simplechat/lambda/index.py` の `request_payload` に `"system": [{"text": "日本語で答えてください。回答は3文以内にし、結論から書いてください。"}]` を足した（2 行の追加）。

    ```diff
    @@ -190,6 +190,8 @@ def lambda_handler(event, context):

             # invoke_model用のリクエストペイロード
             request_payload = {
    +            # 第7回 宿題・実装：応答の指示（システムプロンプト）を加える
    +            "system": [{"text": "日本語で答えてください。回答は3文以内にし、結論から書いてください。"}],
                 "messages": bedrock_messages,
    ```

  - 理由：
    - 回答の長さが変わるので、出力トークンと応答時間で効果を数字で比べられる。
    - 画面で読みやすい長さになる。
    - `model_id` は発展2 で変えるので、ここでは使わなかった。
- plan の差分：`Plan: 0 to add, 1 to change, 0 to destroy.`
  - 変わるのは `aws_lambda_function.chat` だけ。`source_code_hash` が `"97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM=" -> "7NRSd1KGraaYsnWELJMGKmkfvPu6+uUrmGZv5tWtDjs="` に変わり、あわせて `last_modified` も変わる。
  - apply：`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`（8 秒）
- 変更の前後の結果：
  - 比べ方：同じ質問「クラウドとオンプレミスの違いを教えて」を、Lambda を直接呼んで（`aws lambda invoke`、会話の履歴なし）前後 3 回ずつ送った。
  - 変更前の回答（3 回とも同じ形）：「クラウドコンピューティングとオンプレミス（…）は、それぞれ異なる環境でITリソースを提供・管理する方法です。以下に主な違いを示します：### クラウドコンピューティング 1. **リソースの場所**: …」。見出しと箇条書きが続き、3 回とも途中で切れた。
  - 変更後の回答：
    1. クラウドはインターネットを通じて利用されるサービスで、オンプレミスは自社内のサーバーで利用するサービスです。クラウドは柔軟性が高く、オンプレミスはセキュリティが高い傾向があります。柔軟性とセキュリティのどちらを重視するかで選びます。
    2. クラウドはインターネットを通じてサービスを提供される一方、オンプレミスは自社のサーバーを使用する。クラウドは柔軟性が高いが、オンプレミスはセキュリティ性が高い。コスト面ではクラウドが有利であることが多い。
    3. クラウドはインターネットを通じてサービスを利用するのに対し、オンプレミスは自社で設備を設置します。柔軟性が高いのはクラウドで、コスト管理がしやすいのはオンプレミスです。用途に応じて使い分ける必要があります。

  | 比べること | 変更前（3 回） | 変更後（3 回） |
  |---|---|---|
  | 回答の文数 | 多い（見出し・箇条書き） | 3 文 × 3 回 |
  | 日本語か | 日本語 | 日本語 |
  | 結論から書いているか | いいえ（定義と一覧から始まる） | はい（1 文目で違いを言う） |
  | `stopReason` | `max_tokens` × 3（途中で切れた） | `end_turn` × 3 |
  | `outputTokens` | 512（3 回とも上限） | 平均 62（69・57・61） |
  | `inputTokens` | 13 | 36（指示の分 23 増えた） |
  | `Duration` 中央値 / 最大（コールドスタート除く） | 2508 / 2628 ms | 681 / 737 ms |
  | コールドスタート（apply 直後の 1 回目） | 4346 ms | 2785 ms |

  - ログの `Calling Bedrock invoke_model API with payload:` の行に `"system": [{"text": "日本語で答えてください。…"}]` が入っていることも確かめた。
- 戻し方と、戻した結果：
  - `git restore simplechat/lambda/index.py` → `terraform plan`（`Plan: 0 to add, 1 to change, 0 to destroy.`、`source_code_hash` が `7NRS…` → `97za…` に戻る）→ apply（`0 added, 1 changed, 0 destroyed`、7 秒）。
  - 戻したあとに同じ質問を 1 回送ると、見出し付きの長い回答に戻った。ログの `usage` は `inputTokens` 13・`outputTokens` 512（09:24:40 UTC）で、入力が指示の分だけ減り、変更前と同じ値に戻った。
- 気づき・疑問：
  - 変更前の回答は 3 回とも `max_tokens`（512）で途中で切れていた。画面で見ると長い回答が出ているだけに見えるので、ログの `stopReason` を見なければ気づかなかった。元のアプリでも、長い質問をすると利用者に切れた回答が届いている。
  - システムプロンプト 1 行で、出力トークンは約 1/8、応答時間は約 1/4 になった。プロンプトは回答の質だけでなく、費用と速さも決める設定だと分かった。入力は 23 トークン増えたが、出力の減り方のほうがずっと大きい。
  - Terraform はコードの変更を `source_code_hash`（zip の中身のハッシュ）の違いで見つけていた。plan に出たのは Lambda 1 つの更新だけで、ほかのリソースには触れないことを、apply の前に確かめられた。
  - apply のたびに新しい実行環境になり、次の 1 回目はコールドスタートになる（変更前 4346 ms、変更後 2785 ms）。中央値はコールドスタートを除いて比べた。
  - 疑問：「3 文以内」を守っているかは目で数えた。質問を増やして確かめるなら、文の数を数えるテストや、第4回の LLM-as-a-Judge のような自動の評価が必要になりそう。

### 発展1 の記録

- 接続先と、使ったモデル：Gemini API（`generateContent`、`https://generativelanguage.googleapis.com/v1beta/models/{モデル名}:generateContent`）、`gemini-3.5-flash-lite`。
- API の仕様：
  - 認証：ヘッダー `x-goog-api-key` に API キーを入れる。
  - 入力：`contents` の配列（`role` は `user`・`model`、本文は `parts[].text`）。必要なら `generationConfig`。
  - 出力：回答は `candidates[0].content.parts[0].text`、終わり方は `candidates[0].finishReason`（`STOP`）、トークン数は `usageMetadata`。
  - 最小の 1 リクエスト（`桃太郎の話を3行で教えて`）の結果：`HTTP 200`、3 行の回答、`usageMetadata` は `promptTokenCount` 9・`candidatesTokenCount` 78・`totalTokenCount` 87。`parts` には `text` のほかに `thoughtSignature`（長い文字列）も入っていた。
  - Bedrock（Nova）との違い：役割名が `assistant` ではなく `model`。トークン数の名前が `inputTokens`／`outputTokens` ではなく `promptTokenCount`／`candidatesTokenCount`。
- API キーの渡し方：
  - `aws secretsmanager create-secret --name simplechat/gemini-api-key` で、キーを Terraform を通さずに保存した（作成 2026-12-05 09:53 UTC）。Terraform で作ると、キーの値が state ファイルに書かれるため。
  - Terraform では `data "aws_secretsmanager_secret"` で ARN だけを参照し、Lambda の環境変数 `GEMINI_SECRET_ARN` に入れた。
  - 読む権限は、別のリソース `aws_iam_role_policy.chat_lambda_gemini_secret` で、このシークレット 1 つに限った（`Action = "secretsmanager:GetSecretValue"`、`Resource = "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:simplechat/gemini-api-key-…"`）。
  - Lambda は最初の呼び出しで 1 回だけキーを読む（ログに `Loaded the Gemini API key from Secrets Manager` が出る）。キーの値は state・Git・画面・ログのどこにも出ない。
  - plan：`Plan: 1 to add, 1 to change, 0 to destroy.`（権限の追加、Lambda のコード・`MODEL_ID`・`GEMINI_SECRET_ARN` の更新）→ apply：`1 added, 1 changed, 0 destroyed`。
- 観測した失敗と、その原因・修正の根拠（最小の 1 リクエストで、わざと起こした失敗）：

  | 起こし方 | HTTP の番号 | `error.status` | `error.message` | 原因 | 直し方 |
  |---|---|---|---|---|---|
  | モデル名の誤り（`gemini-3.5-flash-litee`） | 404 | `NOT_FOUND` | `models/gemini-3.5-flash-litee is not found for API version v1beta, or is not supported for generateContent. …` | 存在しないモデル名 | 正しいモデル名にする（`ListModels` で使えるモデルを確かめる、とメッセージにある） |
  | キーの誤り（`invalid-key`） | 400 | `INVALID_ARGUMENT`（`reason`：`API_KEY_INVALID`） | `API key not valid. Please pass a valid API key.` | 無効な API キー | 正しいキーを渡す（Lambda では Secrets Manager の値） |

  - 想定とのずれ：認証の誤りは 401 か 403 になると思っていたが、実際は 400 だった。HTTP の番号だけでは「キーの誤り」と「リクエストの形の誤り」を区別できず、`error.details` の `reason`（`API_KEY_INVALID`）を見る必要がある。
  - Lambda 経由の場合：発展1 では、Gemini がエラーを返すと Lambda が `Gemini AI returned HTTP {番号}` の例外を出し、画面には 500 が返る（429 だけは 429）。
- 動作の結果（画面から質問、2026-12-05 10:22 UTC）：

```text
2026-12-05T10:22:38.688000+00:00 2026/12/05/[$LATEST]28d1997fb76f419aa8469debc0b5360d Using model: gemini-3.5-flash-lite
2026-12-05T10:22:39.143000+00:00 2026/12/05/[$LATEST]28d1997fb76f419aa8469debc0b5360d Loaded the Gemini API key from Secrets Manager
2026-12-05T10:22:40.212000+00:00 2026/12/05/[$LATEST]28d1997fb76f419aa8469debc0b5360d Gemini response: {"candidates": [{"content": {"parts": [{"text": "Googleが開発したAIアシスタントです。何かお手伝いできることはありますか？質問や雑談、文章の作成など、何でも気軽に話しかけてくださいね！", "thoughtSignature": "…（省略）…"}], "role": "model"}, "finishReason": "STOP", "index": 0}], "usageMetadata": {"promptTokenCount": 2, "candidatesTokenCount": 38, "totalTokenCount": 40, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 2}], "serviceTier": "standard"}, "modelVersion": "gemini-3.5-flash-lite", "responseId": "7-UTa8LxH_GRiLMPo-zq4QM"}
2026-12-05T10:22:40.214000+00:00 2026/12/05/[$LATEST]28d1997fb76f419aa8469debc0b5360d REPORT RequestId: 746acbb9-4eba-4f1d-a281-ed3f799eaa7e    Duration: 3328.43 ms    Billed Duration: 3655 ms Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 326.19 ms
```

  - キーの読み込み（約 0.5 秒）を含めて `Duration` 3328 ms（コールドスタート、`Init Duration` 326 ms）。Bedrock のとき（STEP 5、同じくコールドスタート）は 2915 ms。どちらも 1 回ずつなので、速さの違いまでは言えない。
- 元に戻した結果：
  - `git restore simplechat/lambda/index.py simplechat/terraform/lambda.tf`、tfvars の `model_id` を `us.amazon.nova-lite-v1:0` に戻した。
  - plan：`Plan: 0 to add, 1 to change, 1 to destroy.`（Lambda のコードと `MODEL_ID` が戻り、`GEMINI_SECRET_ARN` が消え、Secrets Manager を読む権限が消える）→ apply：`0 added, 1 changed, 1 destroyed`。
  - 戻したあとのログ：`Using model: us.amazon.nova-lite-v1:0`（発展2 の手順 4 の前の呼び出し、2026-12-05 15:19 UTC）。
- 気づき・疑問：
  - キーを Terraform で作らないのは、Terraform は作ったものの値を state にすべて書くから。Terraform で管理するのは「どのシークレットを読むか（ARN）」と「読む権限」だけ、と分けると、コードを見せてもキーは漏れない。
  - キーの誤りが 401／403 ではなく 400 だったのは想定外だった。接続先によってエラーの番号の付け方が違うので、付け替えのときはエラー処理（どの番号を利用者にどう見せるか）も見直す必要がある。
  - `gemini-3.5-flash-lite` の応答にも `thoughtSignature` という長い文字列が入っていた。応答をそのままログに書くと、回答の本文より長い文字列がログに残る。ログの量（CloudWatch Logs の料金）を考えると、ログに書く項目を選んだほうがよいと思った。
  - 疑問：キーは Lambda の実行環境ができたときに 1 回だけ読む。キーを入れ替えた（ローテーションした）とき、すでに動いている実行環境は古いキーを使い続けるのか。その間はエラーになるのか。

### 発展2 の記録

- 2-1 判断の基準（Green を出す前に決めたもの）：
  1. Green の呼び出しが 2 件以上あること。足りなければ 30 回の呼び出しを追加する
  2. エラーが 0 件（ログの `Error` の行、集計表の「エラー」「400」の列）
  3. Green のログの `Using model:` がすべて `us.amazon.nova-micro-v1:0`（意図した版に流れている）
  4. 応答時間（`REPORT` の `Duration`、コールドスタートを除いた中央値）が Blue の 2 倍以下
  5. `stopReason` がすべて `end_turn`（`max_tokens` で途中で切れていない）
  6. 回答が質問に沿っている（Green の回答を 2 件、目で読む）
  - 1 つでも満たさなければ切り戻す。コールドスタート（apply 直後の 1 回目）は、Blue・Green の両方に 1 回ずつ出るので、判断には使わない
  - 事前に決めたのは 1 だけで、2〜6 は確かめた項目をあとから基準の形にした
- 2-1 Green の変更：tfvars の `model_id` を `us.amazon.nova-micro-v1:0` に（`stable_version = "1"`、`canary_weight = 0.1`）。Blue＝バージョン 1（nova-lite）、Green＝バージョン 2（nova-micro）。
- 2-1 各段階の plan の最後の行：

  | 段階 | plan の最後の行 | 主な変更 |
  |---|---|---|
  | エイリアス化 | `Plan: 3 to add, 3 to change, 2 to destroy.` | エイリアス `live` の作成、Lambda の `publish = true`、API Gateway の呼び出し先 `uri`、許可（`qualifier = "live"`）とデプロイの置き換え。S3・CloudFront・Cognito の削除はない。`chat_lambda_latest_version = "1"` |
  | カナリア | `Plan: 0 to add, 2 to change, 0 to destroy.` | Lambda の `MODEL_ID` の変更（新しいバージョン 2）、エイリアスに `routing_config` が付く（plan では `(known after apply)`） |
  | 切り替え | `Plan: 0 to add, 1 to change, 0 to destroy.` | `function_version = "1" -> "2"`、`routing_config`（`"2" = 0.1`）が消える |
  | 切り戻し | `Plan: 0 to add, 1 to change, 0 to destroy.` | `function_version = "2" -> "1"` だけ |

- 2-1 カナリアの結果：
  - 30 回の呼び出し：バージョン 1 が 28 回、バージョン 2 が 2 回。

  | バージョン | 呼び出し | 割合 | エラー | 応答時間 ms（中央値 / 最大、コールドスタート除く） | コールドスタート | モデル | stopReason | 出力トークン（平均） |
  |---|---|---|---|---|---|---|---|---|
  | 1（Blue） | 28 | 93% | 0 | 624 / 1292 | 1（3240） | `us.amazon.nova-lite-v1:0` × 28 | `end_turn` × 28 | 80 |
  | 2（Green） | 2 | 7% | 0 | 417 / 417 | 1（2821） | `us.amazon.nova-micro-v1:0` × 2 | `end_turn` × 2 | 50 |

  - Green の回答（2 件、目で読んだ）：「Hello! How can I assist you today? If you have any questions or need information on a particular topic, feel free to let me know. Whether it's something specific or general knowledge, I'm here to help.」など。Blue と同じ内容の挨拶で、途中で切れていない。
  - ログで見た違い：Green は出力が短く（平均 50 と 80）、応答も速い（417 ms と 624 ms）。

  | 基準 | 結果 | 満たす？ |
  |---|---|---|
  | 1. Green が 2 件以上 | 2 件（30 回中、7%） | ○ |
  | 2. エラー 0 件 | エラー 0・400 が 0（Blue・Green とも） | ○ |
  | 3. Green のモデル | `us.amazon.nova-micro-v1:0` × 2 | ○ |
  | 4. 応答時間が Blue の 2 倍以下 | 417 ms（Blue 624 ms、0.67 倍） | ○ |
  | 5. `stopReason` が `end_turn` | `end_turn` × 2 | ○ |
  | 6. 回答が質問に沿っている | 2 件とも挨拶への自然な返事で、最後まで書かれている | ○ |

- 2-1 切り替えたか、切り戻したか、その理由：
  - 基準をすべて満たしたので**切り替えた**。切り替えのあと、30 回すべてがバージョン 2 になった（中央値 418 ms、出力平均 39、`end_turn` × 30、エラー 0）。
  - 1 回目の切り替えは反映されていなかった。tfvars を書き換えたあと、plan と apply が最後まで通っていなかった。そのあとの 60 回の呼び出しはバージョン 1 が 57 回・2 が 3 回で、カナリアのままだった。`get-alias` で `version "1"`、`routing` に `"2": 0.1` が残っていることを確かめ、plan → apply をやり直して切り替えた。
  - その後、手順 6 のとおり時間を測るために切り戻した（品質の問題による切り戻しではない）。
- 2-1 切り戻しにかかった時間：
  - 切り戻すと決めた時刻 15:48:36 → 全部 1 に戻ったと確かめた時刻 15:51:33（Codespaces の時刻、UTC）。**約 3 分**。これには、tfvars を `stable_version = "1"` に書き換える時間、plan を読む時間、10 回の呼び出しを含む。
  - そのうち apply は `real 0m13.297s`（エイリアスの更新は 1 秒）。
  - 10 回の呼び出し：10 回ともバージョン 1。tfvars の `model_id` は nova-micro のままだが、利用者に届くのはバージョン 1（nova-lite）。
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
  - `aws lambda update-alias --function-version 2` で、Terraform を通さずにエイリアスを動かした。
  - そのあとの `terraform plan`：`~ function_version = "2" -> "1"`、`Plan: 0 to add, 1 to change, 0 to destroy.`。実物（2）とコード（1）がずれていることが、普通の変更（`~ update in-place`）として出た。
  - そろえた先：コード（`stable_version = "1"`）。apply で `live` を 1 に戻した。2-2 を始めたときの `get-alias` は `FunctionVersion` = 1、`RoutingConfig` なし。
  - 理由：CLI の変更はコードにも変更履歴にも残らない。ずれたままにすると、次に誰かが apply したときに黙って元に戻る。緊急時に CLI で戻した場合も、あとでコードを同じ状態にして `No changes.` を確かめるか、apply でコードの状態に戻すかのどちらかを必ず行う。
- 2-2 使った AI と、指示：
  - AI：Claude Code（Claude Opus 5.5）。ツールの実行は 1 回ずつ確認が出る設定（自動承認なし）。
  - 役割の分け方：
    - AI が直接行ったこと：手元の AWS CLI での読み取り（`get-alias` など）、`lambda invoke`、CloudWatch Logs の取得と集計。
    - Terraform：CloudShell（us-east-1）で動かした。AI が出したコマンドを自分で読んでから CloudShell に貼り、結果を AI に返した。手元の PC には Terraform を入れていない。
  - 指示（貼り付け）：「`lec07_homework.html` の発展2-2 の Step 3 の AI によるデプロイ → カナリア確認 → 切り替えを行ってください。」。AI は手引きにある指示（Green の変更、10%、判断の基準、3 か所で止まるルール）を読んで進めた。
  - 途中で足した指示：
    - この環境に Terraform を入れず、AWS 上で実行すること
  - Green の変更：`simplechat/lambda/index.py` の `maxTokens` を 512 → 16。Green に流す割合 10%。
  - 判断の基準：
    - Green の呼び出しが 3 件以上（足りなければ追加）
    - エラー 0 件
    - 応答時間（コールドスタート除く）が Blue の 2 倍以下
    - `stopReason` が `max_tokens` でない
    - 1 つでも満たさなければ切り戻す
  - 準備：
    - CloudShell に、state を書いたのと同じ内容：Terraform（1.17.2）と、教材の `simplechat` に発展2 のコードを用意した。
    - 最初の plan は `No changes.` にならなかった（`source_code_hash` だけが変わる）。zip の中身は同じで、ファイルの権限（デプロイ済み 666、CloudShell 644）だけが違っていた。`chmod 666` でそろえると `No changes.` になった。
- 2-2 ① デプロイの報告と、自分の判断：
  - AI の報告：
    - `Plan: 0 to add, 2 to change, 0 to destroy.`
    - Lambda は `source_code_hash` が変わり、新しいバージョンができる。モデル・環境変数・タイムアウトは変わらない。
    - エイリアスに `routing_config` が付き、`function_version` は 1 のまま。
    - 削除・置き換えはない。
    - 準備で `requirements.txt` の権限を変えた。これは「変更してよいファイル」の外だった。
    - 承認後のコマンドは `terraform apply -no-color green.tfplan`（`-auto-approve` なし）。
  - 自分で確かめたこと：
    - 変わるのは `aws_lambda_function.chat` と `aws_lambda_alias.live` 。
    - 差分は `maxTokens` の 1 行と tfvars だけ。
  - 判断：承認。apply の結果は `0 added, 2 changed, 0 destroyed`、Green＝バージョン 4、`live` は `{"4": 0.1}`。
- 2-2 ② カナリアの状況の報告と、自分の判断：
  - 呼び出し：最初の 30 回は全部バージョン 1（Green 0 件）。基準の「3 件以上」に届かないので、AI は 60 回を追加した。合計 90 回のうち Green は 4 件（4.4%）。
  - AI の表：

    | version | 呼び出し | エラー | 応答時間 中央値 / 最大 ms（コールドスタート除く） | コールドスタート | stopReason | 出力トークン 中央値（範囲） |
    |---|---|---|---|---|---|---|
    | 1（Blue） | 86 | 0 | 605 / 1941 | 2 回 | `end_turn` × 86 | 56（31〜253） |
    | 4（Green） | 4 | 0 | 394 / 410 | 1 回 | **`max_tokens` × 4** | **16（16〜16）** |

  - Green の回答は 4 件とも文の途中で切れていた（例：「Hello! How can I assist you today? If you have any questions or need」）。
  - AI の提案：切り戻し。エラーは 0 件で応答も速く見えるが、速いのは 16 トークンで打ち切っているから。利用者には途中で切れた回答が届いている。
  - 自分の集計表：同じ時間帯（2026-12-05 16:33〜16:41 UTC）のログを `aws logs filter-log-events` で保存し、`canary_report.py --file` で集計した。

    | バージョン | 呼び出し | エラー | 400 | 応答時間 中央値 / 最大 ms（コールドスタート除く） | コールドスタート | モデル | stopReason | 出力トークン（平均） |
    |---|---|---|---|---|---|---|---|---|
    | 1 | 86 | 0 | 0 | 605 / 1941 | 2 回 | `us.amazon.nova-lite-v1:0` × 86 | `end_turn` × 86 | 74 |
    | 4 | 4 | 0 | 0 | 394 / 410 | 1 回 | `us.amazon.nova-lite-v1:0` × 4 | `max_tokens` × 4 | 16 |

  - AI の表との違い：なし。回数・エラー・応答時間・コールドスタート・`stopReason`・Green の出力トークンが一致した。Blue の出力トークンは AI の表が中央値（56）、集計ツールが平均（74）で、数え方が違うだけ。合計 90 件で、この時間帯に画面からの質問は混ざっていない。Green のモデルが nova-lite のままなのは、2-2 で変えたのが `maxTokens` だけだから。
  - 判断：承認（切り戻す）。
- 2-2 ③ 切り戻しの報告と、自分の判断：
  - AI が示した plan：`- routing_config { - additional_version_weights = { - "4" = 0.1 } -> null }`、`Plan: 0 to add, 1 to change, 0 to destroy.`。`index.py` は Green のままにし、plan に Lambda の更新を混ぜなかった。
  - apply のコマンドを読んで確かめたこと：`terraform apply -input=false -no-color rollback.tfplan`。承認した plan のファイルを渡していて、`-auto-approve` がない。
  - 適用後：`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`（4 秒）。`live` は `FunctionVersion` 1、`RoutingConfig` なし。
  - 10 回の呼び出し：10 回ともバージョン 1、回答は最後まで返った。
  - 判断：完了（切り戻し済み）。バージョン 4 は残るが、どこからも呼ばれない。
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - 3 か所で止まるルールは守った。承認①〜③では毎回、報告を出して止まり、承認のあとに進んだ。apply は承認した plan のファイルだけで行い、`-auto-approve` は使わなかった。
  - 最初の 30 回で Green が 0 件のとき、推測で判断せず、基準どおり呼び出しを追加した。
  - 手引きが予想していた「回数とエラーだけで切り替えを提案する」誤りは起きなかった。AI は最初の報告で、`stopReason`・出力トークン・回答の本文まで確かめていた。
  - 変更してよいファイルの外を変えた：zip のハッシュをそろえるため、`requirements.txt` の権限を変えた（中身は同じ）。承認①の報告には書いていた。
  - 手元の設定を壊しかけた：`aws configure set sso-session.…` で、`~/.aws/config` の `[default]` に余計な 1 行を書いた。
  - 確かめずに進めようとした操作があった：`~/.aws/config` の読み取り、Lambda のコードを手元にダウンロードしての比較、手元への Terraform の導入。いずれも拒否して止めた（比較は CloudShell の中で行う形に変わった）。
  - ID：報告の文章には書かなかったが、AI が実行したコマンドの出力（`get-alias` の ARN、state のバケット名）にはアカウント ID が出ていた。

  | 観点 | 2-1（自分） | 2-2（AI） |
  |---|---|---|
  | かかった時間 | 切り戻しは、決めてから確かめるまで約 3 分（apply 13 秒）。切り替えは 1 回目が反映されず、やり直した | 準備（CloudShell の用意、`No changes.` の確認）を含めて約 40 分。Green の apply から切り戻しの確認までは約 20 分。切り戻しの apply 4 秒、確認まで約 1 分 |
  | 確かめた範囲 | バージョンごとの回数、集計表（エラー・応答時間・コールドスタート・stopReason・出力トークン）、Green の回答 2 件 | plan の件数と変わる属性、デプロイ済みの zip と中身・権限の比較、90 回の呼び出しのバージョン、ログの集計、回答の本文、切り戻し後の 10 回 |
  | 自分が見落としそうだった点 | 切り替えが反映されていないこと（apply の結果を見ずに、60 回の呼び出しが 57 : 3 だったことで初めて気づいた） | Green は応答が速く（394 ms と 605 ms）エラーも 0 件なので、数字だけなら「よい Green」に見える。速いのは 16 トークンで打ち切っているから |

- 気づき・疑問：
  - **速い・エラー 0 件は「よい」とは限らない**。2-2 の Green は Blue より速く、エラーもなかったが、全件 `max_tokens` で回答が切れていた。応答時間の基準だけなら、打ち切られた Green ほど「よく」見える。2-1・2-2 とも `stopReason` を基準に入れていたので、目で読む件数が少なくても、数字で切り戻しを決められた。
  - **基準を先に全部決めていなかった**。2-1 で Green を出す前に決めたのは「2 件以上」だけで、エラー・モデル・応答時間・`stopReason`・回答の中身は、集計表を見ながら確かめ、あとから基準の形にした。今回は全部が ○ だったので結論は変わらないが、結果を見てから基準を決めると、通る基準を選んでしまうおそれがある（たとえば応答時間の「2 倍以下」は、見てからなら「1.5 倍以下」にも「3 倍以下」にもできる）。2-2 では Green を出す前に `stopReason` を含む基準を決めていたので、全件 `max_tokens` という結果を迷わず「切り戻し」と判断できた。基準は、見る項目としきい値を、Green を出す前にすべて書いておくべきだった。
  - 実装の変更前（`maxTokens` 512）でも、長い質問では全件 `max_tokens` だった。`stopReason` は Green と Blue の比較だけでなく、いつも見ておく値だと思った。
  - **10% は 30 回でも安定しない**。2-1 は 30 回で 2 件（7%）、切り替え前の 60 回で 3 件（5%）、2-2 は最初の 30 回で 0 件、90 回で 4 件（4.4%）だった。10% で 30 回呼んで Green が 0 件になる確率は 0.9 の 30 乗で約 4% あり、偶然でも起こる。「何件以上」という基準を先に決めておいたので、0 件のときに迷わず追加できた。
  - **切り戻しの時間はほとんど人の作業**。apply は 13 秒（エイリアスの更新は 1 秒）、決めてから確かめるまでは約 3 分だった。時間がかかったのは、tfvars を書き換えて plan を読み、呼び出して確かめるところ。エイリアスの番号を変えるだけで戻せるのは、バージョンに作ったときの設定（モデル）が固定されているから。
  - **plan の読み違い**：切り替えの plan に `- "2" = 0.1 -> null` とあり、重みが残るように見えたが、行頭の `-` と `-> null` は「消える」という意味だった。また、tfvars を書き換えただけで apply が通っていなかったので、1 回目の切り替えは反映されていなかった。apply のあとは、`get-alias` で実物を確かめるまでを 1 つの手順にするべきだった。
  - **CLI で直すと、plan は「ずれ」を普通の変更として出す**。plan は誰がなぜ変えたかを示さないので、CLI で戻したことを知らない人が apply すると、黙って元に戻る。緊急時の速さ（CLI）と記録（コード）を両立するには、CLI で戻したあと必ずコードを合わせる、という決まりが要る。
  - **同じ中身でもハッシュが変わる**：CloudShell で作り直した zip は、中身が同じでもファイルの権限が違うだけで `source_code_hash` が変わり、Lambda の更新になった。ビルドする場所が変わると、意図しない更新が plan に混ざる。
  - **AI に任せたときに人が見るべきところ**：AI は 3 か所で止まるルールと判断の基準は守った。一方で、ルールに書いていないところ（手元の設定ファイル、コードのダウンロード、ツールの導入）では、確かめずに進もうとした。承認の 3 か所だけでなく、途中の 1 回ずつの実行の確認が役に立った。
  - 疑問：
    - 2-1 の基準「2 件以上」は少なすぎたか。何件あれば判断してよいかを、割合と回数から決める方法はあるか。
    - 本番では、カナリアの判断（`stopReason`・エラー率）をアラームにして、自動で切り戻すこともできるのか。

## 片付け

- 片付けの状況：済 
- `terraform destroy` の最後の行： Destroy complete! Resources: 37 destroyed.
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：バケット simplechat-tfstate-{
アカウントID}}-us-east-1 を削除しました。
- 発展1 のシークレット（`simplechat/gemini-api-key`）の削除：aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key \
  --force-delete-without-recovery --query Name --output text
simplechat/gemini-api-key
