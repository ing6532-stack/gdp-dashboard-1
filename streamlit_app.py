import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="Chatbot Tester", layout="wide")

# Header
st.title("💬 Chatbot Tester")
st.write("간단한 인터페이스로 모델, 시스템 프롬프트, Temperature, Max Tokens를 테스트해보세요.")

# Sidebar: API key and model settings in an expander
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("OpenAI API Key", type="password", key="api_key")

    with st.expander("Model Settings", expanded=False):
        model = st.selectbox(
            "Model",
            options=["gpt-4o-mini", "gpt-4o", "gpt-4", "gpt-3.5-turbo"],
            index=3,
            help="테스트할 모델을 선택하세요.",
        )
        system_prompt = st.text_area(
            "System Prompt",
            value="You are a helpful assistant.",
            height=120,
            help="시스템(assistant) 동작을 정의하는 프롬프트입니다.",
        )
        temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.7, step=0.01)
        max_tokens = st.slider("Max Tokens", min_value=16, max_value=2048, value=512, step=1)
        show_raw = st.checkbox("Show raw responses", value=False)

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.experimental_rerun()

# Validate API key
if not api_key:
    st.info("사이드바에 OpenAI API 키를 입력하세요.")
    st.stop()

client = OpenAI(api_key=api_key)

# Initialize session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Layout: left chat column, right settings / history
col1, col2 = st.columns([3, 1])

with col1:
    # Display chat messages
    for message in st.session_state.messages:
        role = message.get("role", "user")
        content = message.get("content", "")
        with st.chat_message(role):
            st.markdown(content)

    # Chat input
    if prompt := st.chat_input("메시지를 입력하세요..."):
        # Append user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Build messages including system prompt as the first system message
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.extend([
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ])

        # Call the OpenAI client and stream the response
        try:
            stream = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=float(temperature),
                max_tokens=int(max_tokens),
                stream=True,
            )
        except Exception as e:
            st.error(f"API 요청 중 오류가 발생했습니다: {e}")
        else:
            with st.chat_message("assistant"):
                response = st.write_stream(stream)
                if show_raw:
                    st.write(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

with col2:
    st.subheader("Session Info")
    st.write(f"**Model:** {model}")
    st.write(f"**Temperature:** {temperature}")
    st.write(f"**Max tokens:** {max_tokens}")
    st.markdown("---")
    st.subheader("Instructions")
    st.write("- 사이드바에서 모델과 설정을 변경하고, 하단 입력창에 질문을 입력하세요.")
    st.write("- `System Prompt`는 모델의 역할을 정의합니다.")
    st.write("- `Clear chat`로 대화를 초기화할 수 있습니다.")


