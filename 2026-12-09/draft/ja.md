---
title: "Hermes Agent 1.0 実測：無人のターンは main に push できず、サブエージェントの 250 ステップ上限が消え、Gemini と MCP カタログがコア外へ"
description: "Nous Research の Hermes Agent が 2026-12-08 に v1.0.0「The Olympus Release」を公開した。0.23.6 から上げて実際に変わるのはいくつかの既定値だ。cron、webhook、Kanban の起床など誰も見ていないターンは PR のマージと main への push を拒否する。サブエージェントは既定でステップ上限なし。インストーラのログイン時起動の質問は既定が Yes になった。Gemini プロバイダは google プラグインになり、内蔵 MCP カタログと hermes mcp install は削除された。同じマシンに 0.23.6 と 1.0.0 を入れ、ローカルのテスト用モデルで一つずつ比べ、Codex CLI、OpenCode、Claude Code の無人実行の扱いと並べた。"
author: Remy
pubDate: 2026-12-09T09:30:00+08:00
lang: ja
translatedFrom: hermes-agent-1-0-unattended-guard-subagents-mcp
tags:
  - ai-agents
  - agent-harness
  - ai-coding
  - security
  - developer-tools
series: agent-harness
---

**結論から：** Hermes Agent v1.0.0 は 2026-12-08（北京時間の夜 20:23）に公開された。[1] リリースノートは長いが、見出しのいくつか（プロンプトキャッシュの自動保温、クラッシュ後のサブエージェント再開、質問一つの `hermes setup`、作業が終わるまで待つ再起動）は 0.23.x のパッチ版ですでに入っていた。いま 0.23.6 を使っているなら、1.0 に上げて変わる挙動は五つだ。一つ目、Hermes が自分で始めたターン（cron、webhook、Kanban の起床、サブエージェントの結果が親チャットに戻るとき）は PR のマージ、リリースの公開、`main` や `master` への push ができなくなった。自分で打ったコマンドには影響しない。二つ目、サブエージェントは 250 ステップで止まらなくなり、古い設定の `max_iterations: 250` は初回起動で削除される。三つ目、新規インストールでインストーラが「ログイン時にバックグラウンドで Hermes を動かすか」と聞き、既定の答えが No から Yes に変わった。四つ目、`provider: gemini` には別途 `google` プラグインが必要になった。五つ目、66 件の内蔵 MCP カタログと `hermes mcp install` がなくなり、`hermes mcp add` と新しい `/mcp` ピッカーに置き換わった。

上げるべきか：cron や webhook から Hermes に Git リポジトリを触らせているなら上げたほうがいい。今回いちばん役に立つ変更だ。Gemini に依存している、`hermes mcp install` をスクリプトで使っている、オフラインのマシンで動かしている場合は、下の表の準備をしてから上げてほしい。

| いまの状況 | やること |
| --- | --- |
| アップグレードしたい | 既存のインストールは `hermes update`。新規は `curl -fsSL https://hermes-agent.nousresearch.com/install.sh \| bash`、Docker なら `nousresearch/hermes-agent:stable`。導入後 `hermes --version` が `Hermes Agent v1.0.0` を表示する |
| cron や webhook のジョブで `main` に push する必要がある | 既定ではブロックされる。許可するなら `config.yaml` に `approvals.cron_mode: approve` を書く（webhook、API プラットフォーム、起床系のターンは `approvals.unattended_mode`） |
| サブエージェントがトークン課金で、暴走が心配 | `delegation.max_iterations` に正の整数を書く。移行処理が消すのは値がちょうど 250 の行だけなので、上限を残したいなら別の数にする |
| 新規インストールで、Hermes を常駐させたくない | 質問に `n` と答えるか、インストールスクリプトに `--no-gateway-service` を付ける。すでに入っているなら `hermes gateway uninstall --decline` |
| `model.provider` が `gemini` | 先に `hermes plugins install google` を実行する。既定設定では初回起動時に GitHub からプラグインを取りに行き、オフラインのマシンでは `Unknown provider 'gemini'` で止まる |
| スクリプトで `hermes mcp install <名前>` を使っている | `hermes mcp add <名前> <url>` か `hermes mcp add <名前> -- <コマンド>` に書き換える。カタログから入れたサーバーはそのまま動く |
| Desktop から Hermes Cloud を使い、クラウドのエージェントにこの PC を操作させたい | Settings → Machines → Your computer でオンにし、Ask every time か Always allow を選ぶ。既定はオフ |

{{SVG:matrix}}

## 1.0 は 0.23.6 に何を足したのか

v1.0.0 のノートは v0.23.0 以降の変更をまとめて扱い、v0.23.1 から v0.23.6 までのパッチタグを取りまとめて文書化したと書いている。[1] 0.23.6 のノート自体は短く、Feishu、QQ Bot、DingTalk、Weixin がプラグインになったこと、メモリプロバイダが二つ削除されたことだけを書き、残りは v0.24.0 の整理されたノートに回すとしていた。[2] 実際に出た次の版番号は 1.0.0 だった。だから 1.0 のハイライトを読むときは、0.23.6 ですでに手元にあるものを分けて考える必要がある。

各 PR のマージコミットと v0.23.6 タグの前後関係で見ると、次のものは 0.23.6 にすでに入っている。プロンプトキャッシュの `cache_ttl: auto` と保温の判定（#156101）、中断されたサブエージェントを `delegate_task(action="continue")` で再開する機能（#154163）、無料で始められる質問一つの `hermes setup`（#157746）、アイドルになるまで待つ再起動（#155532）、gateway を再起動せずにメッセージングチャンネルを足す機能の大部分（#160180）。`delegation.auto_resume` の設定と `hermes update --force` も 0.23.6 の既定設定と CLI に存在する。

0.23.6 の後にマージされ、harness の挙動に関わるのは次のものだ。

- **無人のターンはリモートリポジトリに書き込めない（#163453、#163681、#163433）。** 次の節で詳しく扱う。
- **サブエージェントは既定でステップ上限なし（#164764）。** 古い 250 を消す設定移行が付く。
- **インストーラがログイン時起動サービスを既定で入れる（#165216）。** `hermes gateway service-status --json` が増えた。
- **Gemini プロバイダが `google` プラグインへ移った。** 1.0 のノート本文には載っておらず、リリースページ冒頭のテスト免除の注記で一言触れられているだけだ（#166103）。
- **MCP カタログの削除と CLI の整理（#148223、#163637）、新しい `/mcp` ピッカー（#163891）。** 前の二つの PR はノートのアップグレード注意に入っていない。
- **リモートのエージェントがあなたの PC で実行できる（#165743）。** Desktop のみ、既定はオフ。
- **キャッシュ期限前の圧縮チェックが 300 秒ごとから 30 秒ごとになった（#164246）。**

Desktop と Webapp の新しいレイアウトが既定になり、プラグインカタログは 1,051 件から 2,918 件に増えた。これも 1.0 の中身だが、ターミナルでのエージェントの挙動にはあまり関係しないので、この記事では扱わない。[1]

![2 つの版を別フォルダに導入：0.23.6 と 1.0.0 のバージョン情報と、hermes mcp サブコマンドの違い](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/install.webp)

## 誰も見ていないターンは main に push できなくなった

まず Hermes の使われ方から。ターミナルのコーディングエージェントであると同時に、Telegram や Discord のようなチャンネルに常駐し、定期ジョブを回し、webhook を受け、Kanban カードで自分に仕事を振る。多くのターンは人なしで始まる。cron が時刻になる、終わった Kanban カードが購読しているチャットを起こす、バックグラウンドのサブエージェントの結果が親チャットに戻る。こうしたターンでは「承認」を押せる人がいない。

0.23.6 にも一層の保護はあった。`approvals.cron_mode` の既定は `deny` で、cron の中で危険と判定されたコマンドはその場で拒否される。問題は、危険コマンドのルールがリモートリポジトリへの書き込みを含んでいなかったことだ。`git push origin main` や `gh pr merge` はどのルールでも危険扱いではないので、誰も見ていなくても実行された。#163453 の説明には実際の再現がある。終わった Kanban カードが DM を起こし、その起こされたターンでエージェントが `gh pr merge 60 --squash --delete-branch` を何の確認もなく実行した。[3]

1.0 は各ターンがどこから始まったか（`turn_origin`）を記録する。cron、webhook、API プラットフォームはもともと無人のコンテキストだった。今回はそこに Kanban の起床、バックグラウンドプロセスの通知、サブエージェントの結果という三つの起点が加わった。これらのコンテキストで `approvals.cron_mode` または `approvals.unattended_mode` が `deny`（既定）のとき、次のコマンドはすべて拒否される。

- `gh pr merge`
- `gh release create` と `gh release delete`
- `gh api` の書き込みリクエスト（`-X POST` などのメソッド、REST のフィールド指定、GraphQL の mutation）
- `main` か `master` への `git push`。`HEAD:main`、`+main`、`:main`、`--delete main`、`--all`、`--mirror` も含む

判定の前に `timeout 5` や `sh -c "..."` のような外側は剥がされる。feature ブランチへの push は通る。人がいるセッションの挙動はまったく変わらず、自分で打った `hermes chat -q` も人がいる扱いになる。[3]

{{SVG:origin}}

ローカルのベアリポジトリを `origin` にし、テスト用モデルに四つのコマンドを順に要求させて、各版で一つの cron ジョブとして一回ずつ実行した。対照は同じ `git push origin main` を `hermes chat -q` で直接実行したものだ。

![同じコマンド群：0.23.6 の cron は main に push した。1.0.0 は push origin main と sh -c で包んだ HEAD:main をブロックし、feature-x は push し、素の git push はやはり push した](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/unattended-push.webp)

結果は PR の説明どおりで、知っておくべき穴が一つある。

- `hermes chat -q` で `main` に push：両版とも push された。
- cron で `git push origin main`：0.23.6 は push した。1.0.0 は `BLOCKED: Command writes to a remote repository (git push to main/master (default branch)) but cron jobs run without a user present to approve it.` を返し、別の手段で再試行しないようモデルに伝えた。
- cron で `sh -c 'git push origin HEAD:main'`：両版ともブロックし、理由はどちらも「shell command via -c/-lc flag」、つまり `sh -c` 自体が危険扱いだった。危険扱いでない外側 `timeout 20 git push origin HEAD:main` に替えると、0.23.6 は push し、1.0.0 は中のリモート書き込みを見つけてブロックした。
- cron で `feature-x` に push：両版とも push された。
- cron で `main` をチェックアウトしたまま素の `git push`：両版とも push された。コマンドから宛先ブランチが見えないためで、PR 自身が対象外として挙げているケースだ。[3]

運用で役立つ細部もある。一回の cron 実行で全ツール呼び出しが拒否されると、1.0 はその実行を失敗として記録する。`hermes cron runs` に `failed` と「Every tool call in this run was refused before it ran」が出る。ブロックされたジョブが黙って成功扱いになることはない。

許可する方法は二つある。まとめて許可するなら `config.yaml` に `approvals.cron_mode: approve` を書く。試したところ、これで同じ `timeout 20 git push origin HEAD:main` が通った。細かく許可するなら、ブロックメッセージの括弧内のルール説明、たとえば `git push to main/master (default branch)` を `command_allowlist` に入れる。ソースのコメントによれば書き込みの種類ごとにキーが別で、マージを許可しても main への push は許可されない。こちらは試していない。

PR が挙げる他の対象外も覚えておきたい。`git config alias.*` や `gh alias set` で定義したエイリアス、`git --git-dir=/x` のようにつなげた書き方、`gh api graphql --input file.json`（mutation がファイルの中にある）、Docker などのコンテナ系バックエンド（もともとすべてのコマンドチェックを飛ばす）、そして無人のターンの中で起動された `hermes chat -q` だ。最後のものがいちばん悪用しやすい。起こされたターンが `hermes chat -q "..."` を実行すれば、その子プロセスは人がいる扱いになる。[3]

この設計の方向は正しいと思う。Hermes は「このターンを誰が始めたか」で判断していて、入口ごとに覚えておくべきフラグに頼っていない。メッセージングチャンネルに常駐し、自分で定期ジョブを組むエージェントなら、フラグ方式はいつかどこかの入口を漏らす。ただしこれはコマンド文字列の検出で、モデルがうっかり越権するのを止めるものであり、意図的な回避までは防げない。`main` を本当に守るのは、相変わらずリモート側のブランチ保護と、権限範囲を絞ったトークンだ。

このシリーズの前回は [Codex CLI 0.174 の exec 承認](/ja/blog/codex-cli-0-174-exec-approvals-sandbox-reasoning-summaries/) を扱った。並べるとこうなる。

| Harness | 誰も見ていないときの扱い |
| --- | --- |
| Hermes Agent 1.0.0 | ターンの起点で判断。cron、webhook、起床系のターンは既定で危険コマンドを拒否し、さらに PR のマージ、リリース、`gh api` の書き込み、`main` / `master` への push を拒否 |
| Codex CLI 0.174.0 | 承認ポリシーで判断。`codex exec` は設定どおり `on-request` で動き、モデルの権限昇格要求をその場で拒否する。Git のリモート書き込みに特化したルールはない |
| OpenCode 2.4 | automation の shell 権限は作成時に確認。ルールを deny に変えると新規作成は拒否されるが、作成済みのものはそのまま動く（2.4.1 で実測。[OpenCode 2.4 の automations](/ja/blog/opencode-2-4-automations-mcp-events/) を参照） |
| Claude Code | `claude -p` は `--permission-mode` と `--permission-prompts` で決まる。`none` なら確認が出る操作はすべて拒否 |

いちばん違うのは OpenCode と Hermes だ。一方はジョブ作成時に確認し、もう一方はコマンドの実行ごとに確認する。後者のコストはコマンドごとのチェック一回分で、利点はルールを変えればすでに予定されたジョブもすぐ新しいルールに従うことだ。

## サブエージェントは 250 ステップで止まらなくなった

0.23.6 のサブエージェントには 250 ステップの固定上限があった（モデル呼び出し一回と、それが出すツール呼び出しで一ステップ）。メインのエージェントは何か月も前から上限なしだ。#164764 はサブエージェントの既定もそれに合わせた。`delegation.max_iterations` に正の整数を書かない限り上限はない。[4]

試し方は、親がサブエージェントを一つ委任し、テスト用モデルがサブエージェントに `terminal` を 260 回呼ばせてから答えさせるというものだ。

![0.23.6 はサブエージェントを 250 ステップで打ち切り、親は status=completed、exit_reason=max_iterations を受け取った。1.0.0 は 260 まで完走。設定の古い 250 は初回起動後に null になった](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/subagent-step-cap.webp)

0.23.6 は 250 ステップ目で「Iteration budget exhausted (250/250)」を出し、モデルに要約を頼み、要約に失敗したまま結果を親に返した。返った結果の `status` は `completed` で、終わっていないことを示すのは `exit_reason: max_iterations` と `truncated: true` だけだ。親のプロンプトが `status` しか見ていなければ、仕事は終わったと判断してしまう。1.0.0 は 260 ステップを走り切り、`exit_reason: completed` を返した。

アップグレードには設定移行が付く。`delegation.max_iterations` の値が旧既定のちょうど 250 なら初回起動で削除され、それ以外の値は残る。`_config_version: 56` で 250 を書いた設定を使い、1.0 で `hermes chat -q` を一回実行した。その後 `hermes config get delegation.max_iterations` は `null` を返し、バージョンは 57 になった。250 を意図して設定していたなら、上げる前に 249 や 300 などに変えておけば移行は触らない。

ステップ上限がないことは、安全網がないことではない。PR は残る仕組みを挙げている。サブエージェントが 450 秒アイドルになるか、一つのツールで 1,200 秒止まるとハートビート監視が介入する。`delegation.child_timeout_seconds` で非アクティブのタイムアウトを足すこともできる（既定 0、無効）。[4] これらが捕まえるのは止まったサブエージェントで、出費ではない。毎ステップ何かをしているのに終わらないサブエージェントは、1.0 では走り続ける。

非対称な点もある。`hermes setup` の簡易設定は「推奨の既定値を適用」して、設定に `agent.max_turns: 150` を書く。つまりメインのエージェントは 150 ステップで止まるのに、それが委任するサブエージェントには上限がない。トークン課金なら、両方に明示的な数を書いておきたい。

## インストーラは既定で Hermes をログイン時に起動する

Hermes の gateway は常駐プロセスで、メッセージングチャンネル、定期ジョブ、スマートフォン接続はすべてこれに依存する。0.23.6 のインストーラは、メッセージングプラットフォームを設定済みのときだけログイン時起動サービスを入れるか聞き、既定の答えは No だった。#165216 はプラットフォームの有無にかかわらず聞くように変え、既定を Yes にし、質問文を「Run Hermes in the background at login? Routines and phone connections work without opening Hermes.」に書き換えた。[5]

インストールスクリプトは setup の後で `hermes gateway install --if-missing` を実行する。両方の版で実行した。

![0.23.6 はメッセージングプラットフォーム未接続なのでスキップ。1.0.0 は [Y/n] と聞き、n の後に decline を記録し、service-status がその選択を返す](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/login-service.webp)

`n` と答えると、1.0 は設定に `gateway.service_install_choice: decline` を書き、以後は聞かない。新しい `hermes gateway service-status --json` は `available`、`backend`（Linux では `systemd`）、`installed`、`enabled`、`choice` を含む JSON を一行で返すので、ヘルスチェックのスクリプトに使いやすい。0.23.6 にこのサブコマンドはない。

PR は変わらない場面も挙げている。`--non-interactive` のインストール、CI、Docker、Nix、Termux、そしてリモートのマシンにつないだ Desktop のウィンドウは、システムサービスを入れたり変えたりしない。非対話のインストールでサービスを入れたいなら `--install-gateway-service` を明示する。[5] 対話インストールの段階で断るなら、インストールスクリプトに `--no-gateway-service` を付ける。setup より前に decline が記録される。

この変更は cron のブロックと並べて初めて筋が通る。Hermes 1.0 は「ずっと動いている」エージェントになろうとしていて、ログインした時点から定期ジョブとチャンネルをバックグラウンドで回す。既定で常駐すれば誰も見ていないターンが増えるので、そのターンにできることを先に絞る必要があった。

## Gemini と MCP カタログがコアの外へ出た

どちらも「入れれば最初からあった」ものが「別に入れる」ものになった。アップグレード直後にいちばん壊れやすい。

まず Gemini。`model.provider: gemini` と偽の `GEMINI_API_KEY` だけを書いた設定で `hermes chat -q hello` を実行し、外向きの通信はローカルプロキシですべて拒否した。

![0.23.6 は generativelanguage.googleapis.com に直接接続した。1.0.0 は Unknown provider 'gemini' を出して google プラグインを案内した。自動インストールを許可すると、先に GitHub からプラグインを取りに行った](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/gemini-plugin.webp)

0.23.6 は Gemini を内蔵していて、`generativelanguage.googleapis.com` に直接つなぐ。1.0.0 は `security.allow_lazy_installs: false` なら Google に何も送らず、「Unknown provider 'gemini'」を出して `hermes plugins install google` を勧める。`allow_lazy_installs` の既定は `true` で、その場合 1.0.0 はまず `github.com/NousResearch/hermes-official-plugins` からプラグインを取りに行き、取れなかったときだけ同じエラーを出す。ネットにつながったマシンならほとんど気づかない。オフラインのマシンや、外向き通信に承認が要る社内ネットワークでは、プラグインを先に入れておく必要がある。

次に MCP。0.23.6 には 66 件の内蔵 MCP カタログがあり、`hermes mcp install deepwiki` の一行で入り、引数なしの `hermes mcp` もこのカタログを開いた。1.0 はこれを丸ごと削除した（#148223）。22 件はすでに Nous のホスト型コネクタ、33 件は Composio のツールキットへの移行中、9 件は `hermes mcp add <名前> --url …` で手動追加、ローカルの 2 件（Unreal Engine、n8n）は公式プラグインになった。[6] 続いて #163637 が移行用に残っていた `install`、`catalog`、`picker` サブコマンドを削除した。[7] この二つの PR は 1.0 のアップグレード注意に入っていない。

![0.23.6 は mcp install が使え、enable、disable、--json はない。1.0.0 では install がなくなり、add の -- 形式、enable、disable、list --json が増えた](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/mcp-cli.webp)

`echo` と `add` の二つのツールだけを持つローカルの stdio サーバーで両版を比べた。

- `hermes mcp install deepwiki`：0.23.6 は導入して設定に書いた。1.0.0 は「'install' is not a `hermes mcp` command」で終了コード 2。
- `hermes mcp add demo -- <コマンド> <引数>`：受け付けるのは 1.0.0 だけ。旧来の `--command … --args …` も 1.0.0 で使える。
- `hermes mcp disable demo`、`enable demo`、`list --json`：1.0.0 にだけある。`list` の状態列は「✓ enabled」から「✗ disabled」に変わり、設定に `enabled: false` が入る。
- 旧カタログから入れたサーバー（上の deepwiki など）は `mcp_servers` にあり、1.0 でも普通に読み込まれる。

1.0 で引数なしの `hermes mcp`（またはチャットで `/mcp`）を開くと三段のピッカーになる。サーバーを選び、ツール表示、再接続、無効化、サインイン、サインアウトを選び、最後にツールのチェックリストがある。チェックを外すと設定の `tools.include` に書かれ、開いているセッションは再接続なしで反映する。[8]

![1.0.0 の hermes mcp ピッカー：demo、View tools。add のチェックを外すと設定は include: [echo] だけになる](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/mcp-picker.webp)

プラグインに同梱された MCP サーバーもここで無効にできるようになった。0.23.6 では REST エンドポイントがそれらに 409 を返し、Desktop にもスイッチがなかった。[8]

## リモートのエージェントがあなたの PC で実行する：既定はオフ

1.0 のハイライトの一つ目がこれだ。エージェントが Hermes Cloud、SSH ホスト、リモート URL で動いているとき、Desktop を開いている PC でターミナルコマンドを実行し、ファイルを読み書きできる。[1] Desktop（Electron）にしかないので試していない。以下は 1.0.0 のソースと #165743 の説明から読んだものだ。[9]

- 設定は Desktop のユーザーデータフォルダの `user-device.json` に保存される。ファイルがない、または読めないときはモード `off` として扱う。選べるのは Ask every time（チャットに Allow once、Allow for this chat、Deny のカード）と Always allow。
- Desktop が自分の PC を申告するのは、別のマシンにつないでいるときだけ。Webapp や、Desktop が自分のローカル gateway と話している場合は、この選択肢自体が出ない。
- モデルの `terminal`、`read_file`、`write_file`、`patch`、`search_files` に `device` 引数が増える。既定は `agent` で、`user` があなたの PC を指す。危険コマンドの承認はそのまま効く。
- あなたの PC で実行されるコマンドの環境変数からは、名前に `TOKEN`、`SECRET`、`PASSWORD`、`PASSWD`、`CREDENTIAL` を含むもの、`_KEY` で終わるもの、`HERMES_`、`npm_config_`、`ELECTRON_` で始まるものが取り除かれる。リリースノートは API キーにしか触れていないが、実際の範囲はもっと広い。
- 出力は末尾 1 MiB まで保持する。既定のタイムアウトは 180 秒、最大 24 時間で、タイムアウトするとプロセスツリーごと終了する。

環境変数を取り除けば `env` での直接の漏えいは止まるが、`cat ~/.aws/credentials` は止まらない。認証情報のファイルはディスクにあり、危険コマンドの承認がファイル読み取りを危険と見なすとは限らない。だから私は Ask every time のままにして、Always allow は選ばない。比較として、OpenCode 2.4.6 は同じ日に企業向けの管理ポリシーを足した。`experimental.server.pair` を deny にすると、ペアリングリンク、ペアリング済みセッション、ループバック以外のリクエスト、リモートトンネルをまとめて止められる。[10] 両者ともローカルマシンの遠隔操作にブレーキを足していて、方向は同じだ。Hermes は一台の PC にスイッチを置き、OpenCode は組織全体のポリシーに置いた。

## プロンプトキャッシュの保温：0.23 からあり、1.0 で時機が変わった

リリースノートは「自分で管理するプロンプトキャッシュ」をハイライトに挙げているが、中核は 0.23.6 にすでにある。`prompt_caching.cache_ttl` の既定は `auto` で、人が入力しているチャットは 1 時間、サブエージェント、cron、一回きりの実行は 5 分だ。[1] キープアライブを送るかどうかは `agent/prompt_cache_lifecycle/economics.py` が計算する。キープアライブは接頭辞にキャッシュ読み取り価格を払い、期限切れ後の書き直しは書き込み価格を払う。これまでのキープアライブ代と次の一回の合計が書き直し一回分を超えるなら止める。1,024 トークン未満の接頭辞は温めない。

このファイルは両版でまったく同じだ。直接呼び出し、Sonnet 級の定価（100 万トークンあたり入力 3 ドル、出力 15 ドル、キャッシュ読み取り 0.30 ドル、1 時間キャッシュ書き込み 6 ドル）で三つの接頭辞サイズを計算した。

![Hermes 自身の economics.py：800 トークンは温めない。2 万と 10 万トークンはどちらも 18 回で停止。両版で同じ結果](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/cache-economics.webp)

{{SVG:cache}}

キープアライブの回数は読み取り価格と書き込み価格の比だけで決まり、接頭辞の大きさには関係しない。この価格では読み取りが書き込みの 1/20 なので、18 回で止まる。その後 Hermes はキャッシュが切れる前にアイドルのチャットを圧縮し、戻ってきたときにはずっと小さな文脈を送ることになる。

1.0 が変えたのはこの圧縮の時機だ。#164246 によれば、0.23.6 の gateway は 300 秒ごとにしかキャッシュの期限の縁を確認せず、5 分のキャッシュは圧縮の前に切れていることが多かった。1.0 は 30 秒ごとに確認し、キャッシュが切れる約 40 秒前に圧縮を始める。[11] リリースノートは、長い応答を生成している間にも 1.0 がキャッシュを温め続けると書いている。どちらも実際のプロバイダの課金がないと確かめられず、試していない。

## おすすめの設定

cron やメッセージングチャンネルから Hermes に Git リポジトリを触らせるなら、アップグレード後の `config.yaml` はこうする。

```yaml
approvals:
  cron_mode: deny          # 既定値。後で設定を読む人のために明示する
  unattended_mode: deny
delegation:
  max_iterations: 400      # トークン課金ならサブエージェントに明示的な上限を
agent:
  max_turns: 150           # メインのエージェントも同様
security:
  allow_lazy_installs: false   # オフラインや外向き通信が管理されたマシンではプラグインを手で入れる
```

リモート側のブランチ保護はそのまま有効にし、cron が使うトークンには必要なリポジトリと権限だけを与える。アップグレードの順番は、（Gemini を使うなら）まず `hermes plugins install google`、次に `hermes update`、それから `hermes cron runs` と `hermes mcp list` を実行し、新しいルールで定期ジョブがまとめて `failed` になっていないこと、MCP サーバーが残っていることを確かめる。

Hermes と他のオープンソースの個人エージェントをメモリや定期ジョブで比べるなら、サイト内の [OpenClaw、Hermes Agent、nanobot、NanoClaw の比較](/ja/blog/openclaw-hermes-nanobot-nanoclaw-personal-agents-compared/) に実測がある。権限とサンドボックスがどこまで効くかは [sandboxing is not enough](/blog/sandboxing-not-enough-rogue-agents-authority/)（英語）、harness の既定値がなぜコストと挙動を決めるかは [control the harness, control the cost](/blog/control-the-harness-control-the-cost/)（英語）を参照してほしい。

## 試したこと、試していないこと

試したこと（Linux x64。0.23.6 と 1.0.0 をそれぞれ Git タグから別フォルダに導入、Python 3.14.10。毎回まっさらな `HOME`、`HERMES_HOME`、`XDG_*` を使用。モデルへのリクエストはローカルの Chat Completions 互換エンドポイントに送り、それ以外の HTTPS はローカルプロキシで拒否。実際のアカウントやキーは使っていない）：[12]

- cron のターンと `hermes chat -q` での `git push origin main`、`sh -c` と `timeout` で包んだ `HEAD:main`、feature ブランチへの push、素の `git push`。`approvals.cron_mode: approve`。全呼び出しが拒否されたときの実行状態。
- サブエージェントによる 260 回連続のツール呼び出し。`max_iterations: 250` の設定移行。簡易設定が書く `agent.max_turns`。
- `hermes gateway install --if-missing` の質問と既定値。`hermes gateway service-status --json`。
- 両版、二つの `allow_lazy_installs` の値での `provider: gemini` の挙動と外向き通信。
- `hermes mcp` の install、二つの形式の add、enable、disable、`list --json`、1.0 のピッカーとツールの切り替え。
- `hermes setup` の最初の画面（両版で同じ）。プロンプトキャッシュの保温判定関数。

試していないこと：

- リモートのエージェントによるこの PC での実行と、作り直された Desktop と Webapp。Desktop と Hermes Cloud のアカウントが必要。
- 無人の起点のうち Kanban の起床、webhook、サブエージェント結果の戻り。試したのは cron だけ。`gh` 関連のルール（テスト機で `gh` にサインインしていない）と、`command_allowlist` での許可。
- 実際のプロバイダでのキャッシュヒット、キープアライブ、期限前の圧縮。生成中の保温。
- `delegation.auto_resume` とクラッシュ後のサブエージェント再開、アイドル待ちの再起動、再起動なしのチャンネル追加（いずれも 0.23.6 にすでにある）。
- 無料モデルでの開始（Nous への接続が必要）。Windows と macOS でのログイン時起動サービス。

## 参考資料

1. Hermes Agent v1.0.0 リリースノート：<https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.0>
2. Hermes Agent v0.23.6 リリースノート：<https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6>
3. PR #163453 A turn nobody is watching can no longer merge a PR or push to main：<https://github.com/NousResearch/hermes-agent/pull/163453>
4. PR #164764 subagents get an unlimited iteration budget by default：<https://github.com/NousResearch/hermes-agent/pull/164764>
5. PR #165216 install persistent login gateway service by default：<https://github.com/NousResearch/hermes-agent/pull/165216>
6. PR #148223 delete the in-tree MCP catalog：<https://github.com/NousResearch/hermes-agent/pull/148223>。#166103（Gemini が google プラグインへ移った後のテスト調整）：<https://github.com/NousResearch/hermes-agent/pull/166103>
7. PR #163637 simplify hermes mcp CLI：<https://github.com/NousResearch/hermes-agent/pull/163637>
8. PR #163891 interactive /mcp picker and unified plugin MCP server enable/disable：<https://github.com/NousResearch/hermes-agent/pull/163891>
9. PR #165743 a remote or Cloud agent can act on your own computer through the Desktop app：<https://github.com/NousResearch/hermes-agent/pull/165743>。ソース：v1.0.0 の `apps/desktop/electron/user-device/`
10. OpenCode v2.4.6 リリースノート：<https://github.com/anomalyco/opencode/releases/tag/v2.4.6>
11. PR #164246 Idle chats compact before their prompt cache ends：<https://github.com/NousResearch/hermes-agent/pull/164246>。PR #156101 one prompt-cache clock：<https://github.com/NousResearch/hermes-agent/pull/156101>
12. スクリーンショット中の `RUN:<コマンド>`、`DELEGATE:<N>` といった入力は、テスト用モデル側に対応するツール呼び出しを順に出させるための指示。PR が 0.23.6 に入っているかどうかは、各 PR のマージコミットと v0.23.6 タグの比較で判断した。
