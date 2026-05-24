import streamlit as st
from strands import Agent
from strands.tools.mcp import MCPClient
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from strands.models.bedrock import BedrockModel
import os
from pathlib import Path

# Model ID
MODEL_ID = "global.anthropic.claude-sonnet-4-6"
# toio-mcp server path
TOIO_MCP_DIR = Path(__file__).parent.parent.parent / "vendor" / "toio-mcp"


def get_mcp_client():
    """Create MCP client for toio-mcp"""
    server_params = StdioServerParameters(
        command="uv",
        args=["--directory", str(TOIO_MCP_DIR), "run", "server.py"],
    )
    def make_client():
        return stdio_client(server_params)
    return MCPClient(make_client)


def create_agent():
    """Create Strands Agent with toio-mcp tools"""
    mcp_client = get_mcp_client()
    
    # Use Claude Sonnet via AWS Bedrock
    # Region is read from AWS CLI config (aws configure)
    model = BedrockModel(
        model_id=MODEL_ID,
    )
    
    agent = Agent(
        model=model,
        tools=[mcp_client],  # Register toio-mcp as MCP tool
        system_prompt="""あなたは toio Core Cube を操作するアシスタントです。
ユーザーの指示に従って、toio-mcp のツールを使って toio を制御してください。

## 利用可能なツール
- move_to: toioを指定座標に移動
- rotate_cube: toioを回転
- get_cube_info: toioの状態を取得
など。

## Waypoiht
地点名とそれぞれの座標は次の通りだよ。
A: X = 120, Y = 160
B: X = 220, Y = 160
C: X = 220, Y = 330
D: X = 120, Y = 330
O: X = 160, Y = 250

- 上記の ABCD の四角形から出すぎないようにしてください。
- 指定場所への移動の誤差は +- 15 として、この範囲内なら到着したと判断してください。

## スピード
- モーターのスピード は 10 を max にして。
- スピード 10 なら、700ms で 15 ぐらい進む。

## 角度
- 角度は 0 ～ 359 であらわされる。右に90度回ると 90。左に90度回ると 270 になる。
- 右回りは、左モーターを +10、右モーターを -10 にして。
- 左回りは、左モーターを -10、右モーターを +10 にして。
- このスピードなら 90 度回るのに、800ms かかります。

自然な日本語で応答し、操作内容を説明してください。""",
    )
    return agent


def main():
    st.set_page_config(page_title="toio Direct Control Chat", page_icon="🤖")
    st.title("🤖 toio Direct Control Chat")
    st.caption("Streamlit + Strands Agent で toio-mcp を操作")
    
    # Sidebar
    with st.sidebar:
        st.header("設定")
        st.markdown("""
チャット欄に自然言語で toio への指示を入力
   - 「前に進んで」
   - 「右に90度回転」
   - 「現在の位置を教えて」
""")
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent" not in st.session_state:
        st.session_state.agent = None
    
    # Agent initialization
    if st.session_state.agent is None:
        with st.spinner("toio-mcp に接続中..."):
            try:
                st.session_state.agent = create_agent()
                st.success("toio-mcp に接続しました！")
            except Exception as e:
                st.error(f"接続エラー: {e}")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("toio に指示を入力..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get response from agent
        if st.session_state.agent:
            with st.chat_message("assistant"):
                with st.spinner("toio を操作中..."):
                    try:
                        response = st.session_state.agent(prompt)
                        st.markdown(response)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": response}
                        )
                    except Exception as e:
                        error_msg = f"エラーが発生しました: {e}"
                        st.error(error_msg)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": error_msg}
                        )
        else:
            st.warning("エージェントの初期化に失敗しました。AWS 認証情報を確認してください。")


if __name__ == "__main__":
    main()