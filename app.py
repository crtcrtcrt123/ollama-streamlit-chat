import streamlit as st
import requests
import json

OLLAMA_API = "http://localhost:11434"


def get_models():
    try:
        resp = requests.get(f"{OLLAMA_API}/api/tags", timeout=5)
        models = resp.json().get("models", [])
        return [m["name"] for m in models]
    except Exception:
        return []


def stream_chat(model, messages):
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
    }
    try:
        with requests.post(
            f"{OLLAMA_API}/api/chat",
            json=payload,
            stream=True,
            timeout=120,
        ) as resp:
            for line in resp.iter_lines():
                if line:
                    chunk = json.loads(line)
                    yield chunk.get("message", {}).get("content", "")
    except Exception as e:
        yield f"\n\n❌ 连接 Ollama 失败: {e}"


st.set_page_config(page_title="Ollama Chat", page_icon="🦙", layout="centered")

# --- Sidebar ---
with st.sidebar:
    st.title("⚙️ 设置")
    models = get_models()
    if not models:
        st.error("未检测到 Ollama 模型，请确认 ollama 正在运行")
        model = None
    else:
        model = st.selectbox("选择模型", models, index=0)

    with st.expander("高级设置"):
        temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
        system_prompt = st.text_area(
            "System Prompt", "你是一个有帮助的AI助手。请用中文回答。"
        )

    if st.button("🗑️ 清空对话", use_container_width=True):
        st.session_state.messages = []

    st.divider()
    st.caption(f"已加载 {len(models)} 个模型")

# --- Main ---
st.title("🦙 Ollama + Qwen 聊天")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
if prompt := st.chat_input("输入消息...", disabled=model is None):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Build message list with system prompt
    api_messages = [{"role": "system", "content": system_prompt}]
    api_messages += [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full = ""
        for token in stream_chat(model, api_messages):
            full += token
            placeholder.markdown(full + "▌")
        placeholder.markdown(full)

    st.session_state.messages.append({"role": "assistant", "content": full})
