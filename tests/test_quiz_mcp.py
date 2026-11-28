"""第6回 宿題（実装）: make_quiz を MCP サーバーで公開し、範囲外の回の伝わり方を確かめる。

LLM も API キーも使わない。モデルの代わりに FunctionModel（決めた引数でツールを呼ぶ偽モデル）を使い、
app/mcp_servers.json の glossary サーバーを実際に起動して（stdio）、モデルに何が渡るかを見る。
"""

import json

import pytest
from pydantic_ai.exceptions import UnexpectedModelBehavior
from pydantic_ai.messages import ModelResponse, RetryPromptPart, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.models.test import TestModel

from app import tools
from app.mcp_agent import MCP_CONFIG, build_mcp_agent

QUIZ_TOOL = "glossary_make_quiz"  # 設定ファイルのサーバー名 "glossary" が前に付く


# ---- 関数そのもの（MCP を通さない） ----


def test_make_quiz_returns_question_and_answer():
    quiz = json.loads(tools.make_quiz(2))
    assert set(quiz) == {"question", "answer"}
    assert quiz["question"].endswith("の意味は？")


@pytest.mark.parametrize(
    ("lecture", "reason"),
    [
        (99, "範囲外"),  # 用語集にある最後の回より後
        (0, "1 以上の整数"),  # 回の番号として使えない
        (-1, "1 以上の整数"),
        (5, "まだ登録されていません"),  # 範囲内だが用語集に用語がない回
    ],
)
def test_out_of_range_is_returned_as_message(monkeypatch, lecture, reason):
    monkeypatch.delenv("AIE_QUIZ_ERROR", raising=False)
    message = tools.make_quiz(lecture)  # 例外にならず、文が返る
    assert message.startswith("問題を作れませんでした")
    assert reason in message
    # 作れる回の一覧と、モデルが次にすべきことが入っている
    for n in tools.quiz_lectures():
        assert f"第{n}回" in message
    assert "利用者に伝えて" in message


# ---- MCP サーバーを通したとき ----


def _glossary_config(tmp_path, error_mode=None):
    """設定のうち glossary サーバーだけを使う。error_mode を渡すと "env" で範囲外の伝え方を切り替える。"""
    config = json.loads(MCP_CONFIG.read_text(encoding="utf-8"))
    spec = dict(config["mcpServers"]["glossary"])
    env = {k: v for k, v in spec.pop("env", {}).items() if k != "AIE_QUIZ_ERROR"}  # 比較中の設定が残っていても影響させない
    if error_mode:
        env["AIE_QUIZ_ERROR"] = error_mode
    if env:
        spec["env"] = env
    path = tmp_path / "mcp_servers.json"
    path.write_text(json.dumps({"mcpServers": {"glossary": spec}}), encoding="utf-8")
    return path


def _model_calling(*lectures):
    """make_quiz を、決めた回の番号で順に呼び、最後に文章で答える偽モデル。"""
    calls = iter(lectures)

    def respond(messages, info: AgentInfo) -> ModelResponse:
        lecture = next(calls, None)
        if lecture is None:
            return ModelResponse(parts=[TextPart("最終回答")])
        return ModelResponse(parts=[ToolCallPart(QUIZ_TOOL, {"lecture": lecture})])

    return FunctionModel(respond)


def _parts(result, kind):
    return [p for m in result.all_messages() for p in m.parts if isinstance(p, kind)]


def test_server_exposes_make_quiz(tmp_path):
    model = TestModel(call_tools=[])
    build_mcp_agent(_glossary_config(tmp_path)).run_sync("ツール一覧", model=model)

    tools_seen = {t.name: t for t in model.last_model_request_parameters.function_tools}
    assert QUIZ_TOOL in tools_seen
    assert tools_seen[QUIZ_TOOL].parameters_json_schema["properties"]["lecture"]["type"] == "integer"


def test_return_message_reaches_model_as_tool_return(tmp_path):
    result = build_mcp_agent(_glossary_config(tmp_path)).run_sync("第99回のクイズ", model=_model_calling(99))

    returns = _parts(result, ToolReturnPart)
    assert [r.tool_name for r in returns] == [QUIZ_TOOL]
    assert "第99回" in str(returns[0].content)
    assert "問題を作れる回" in str(returns[0].content)
    assert not _parts(result, RetryPromptPart)  # エラー扱いにはならない


def test_value_error_message_is_hidden_by_mcp_server(tmp_path):
    """ふつうの例外は「想定外の失敗」とみなされ、メッセージはサーバーの外に出ない。"""
    agent = build_mcp_agent(_glossary_config(tmp_path, "value_error"))
    result = agent.run_sync("第99回のクイズ", model=_model_calling(99, 2))

    errors = _parts(result, RetryPromptPart)
    assert [e.tool_name for e in errors] == [QUIZ_TOOL]
    assert str(errors[0].content) == "Error executing tool make_quiz"  # 理由も作れる回も届かない


def test_tool_error_message_reaches_model_as_retry(tmp_path):
    """MCP の ToolError は「想定した失敗」とみなされ、メッセージがエラーとしてモデルに届く。"""
    agent = build_mcp_agent(_glossary_config(tmp_path, "tool_error"))
    result = agent.run_sync("第99回のクイズ", model=_model_calling(99, 2))

    errors = _parts(result, RetryPromptPart)
    assert len(errors) == 1
    assert "問題を作れる回" in str(errors[0].content)
    # Pydantic AI は、エラーに「直してもう一度」という指示を足してモデルに渡す
    assert "try again" in errors[0].model_response()


def test_raising_twice_stops_the_agent(tmp_path):
    """例外にした場合、モデルが同じ範囲外の回で呼び直すと、再試行の上限を超えて実行が止まる。"""
    agent = build_mcp_agent(_glossary_config(tmp_path, "tool_error"))
    with pytest.raises(UnexpectedModelBehavior, match="max retries"):
        agent.run_sync("第99回のクイズ", model=_model_calling(99, 99))
