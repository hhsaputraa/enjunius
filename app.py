# app.py (versi Agent Tahan Banting & Anti Error)

import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_community.tools.tavily_search import TavilySearchResults
import markdown as md

# Muat API Key dari file .env di awal
load_dotenv()

# --- Konfigurasi "Otak" Agent ---

# Opsi: Untuk pertanyaan yang sangat kompleks, model lebih besar mungkin lebih baik
# llm = ChatGroq(model="llama3-70b-8192") 
llm = ChatGroq(model="openai/gpt-oss-120b")

tools = [TavilySearchResults(
    max_results=3,
    description="Berguna untuk mencari informasi terkini tentang dunia, berita, sains, dan topik-topik umum lainnya."
)]

prompt = ChatPromptTemplate.from_messages([
    ("system", "Kamu adalah asisten yang sangat kuat dan bisa mencari informasi di internet."),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

agent = create_tool_calling_agent(llm, tools, prompt)

# --- PERBAIKAN 1: Membuat Agent Lebih Tahan Banting ---
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True # Agent akan mencoba memperbaiki diri jika ada error
)

# --- Antarmuka (UI) Streamlit ---

st.title("Enjunius")
st.caption("Otak Enjun yang Jenius")

# =========================
# Tambahan: Bubble UI Modern (opsional dapat dimatikan)
# =========================
USE_BUBBLE_UI = True  # set ke False untuk kembali ke tampilan chat default Streamlit

# — UI: Modern chat bubbles ala ChatGPT —
CHAT_CSS = """
<style>
:root {
  --bg: transparent;
  --user-bg: #2A5BA8;
  --user-text: #ffffff;
  --ai-bg: #1f2937;
  --ai-text: #e5e7eb;
  --bubble-radius: 16px;
  --bubble-shadow: 0 4px 14px rgba(0,0,0,0.08);
  --maxw: 780px;
}
.chat-container {
  max-width: var(--maxw);
  margin: 0 auto;
  padding: 8px 12px 80px;
}
.msg {
  display: flex;
  gap: 12px;
  margin: 10px 0 14px;
}
.msg.user { justify-content: flex-end; }
.msg.ai   { justify-content: flex-start; }
.msg .avatar {
  flex: 0 0 36px;
  width: 36px; height: 36px;
  border-radius: 50%;
  display: grid; place-items: center;
  font-size: 18px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}
.msg.user .avatar { order: 2; background: #e8ecff; color: #2443d6; }
.msg.ai   .avatar { order: 0; background: #e8eef6; color: #0f172a; }
.msg .bubble {
  max-width: min(92%, 640px);
  padding: 12px 14px;
  border-radius: var(--bubble-radius);
  box-shadow: var(--bubble-shadow);
  line-height: 1.55;
  font-size: 0.98rem;
  white-space: pre-wrap;
  word-wrap: break-word;
}
.msg.user .bubble {
  order: 1;
  background: var(--user-bg);
  color: var(--user-text);
  border-top-right-radius: 6px;
}
.msg.ai .bubble {
  order: 1;
  background: var(--ai-bg);
  color: var(--ai-text);
  border-top-left-radius: 6px;
}
.msg .bubble p { margin: 0.25rem 0; }
.msg .bubble ul { margin: 0.25rem 0 0.25rem 1.25rem; }
.msg .bubble code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  background: rgba(0,0,0,0.06);
  padding: 1px 6px; border-radius: 6px;
}
.msg .bubble pre code {
  display: block; padding: 12px; border-radius: 10px;
  overflow-x: auto; background: #0b1020; color: #e8edf7;
}
.msg .meta {
  font-size: 12px; opacity: 0.65; margin-top: 6px;
}
@media (max-width: 520px) {
  .msg .bubble { max-width: 92vw; }
}
</style>
"""
if USE_BUBBLE_UI:
    st.markdown(CHAT_CSS, unsafe_allow_html=True)
    st.markdown(
        """
        <div class="chat-container">
          <div style="text-align:center; opacity:.65; font-size:14px; margin: 6px 0 16px;">
            Mulai percakapan👋
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

from datetime import datetime

def render_bubble(role: str, content: str, ts: str | None = None):
    """
    role: "user" | "assistant"
    content: markdown text -> dikonversi ke HTML, lalu dibungkus dalam 1x st.markdown
    """
    if not USE_BUBBLE_UI:
        return

    avatar = "😹" if role == "user" else "🤖"
    role_cls = "user" if role == "user" else "ai"

    # Konversi markdown ➜ HTML sekali saja, supaya bisa dimasukkan ke <div class="bubble">
    html_content = md.markdown(
        content,
        extensions=["fenced_code", "tables", "codehilite"]
    )

    meta_html = f'<div class="meta">{ts}</div>' if ts else ""

    # Satu panggilan saja ➜ DOM rapi, teks masuk bubble
    st.markdown(
        f"""
<div class="chat-container">
  <div class="msg {role_cls}">
    <div class="avatar">{avatar}</div>
    <div class="bubble">
      {html_content}
      {meta_html}
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True
    )


# =========================
# Akhir tambahan UI Bubble
# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

# === Render pesan lama ===
if USE_BUBBLE_UI:
    for message in st.session_state.messages:
        render_bubble(message["role"], message["content"], message.get("ts"))
else:
    # (BARIS ASLI DIPERTAHANKAN UTUH)
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

if user_input := st.chat_input("Tanyakan apa saja, termasuk berita terkini..."):
    
    if USE_BUBBLE_UI:
        # Simpan & render user (bubble)
        now_str = datetime.now().strftime("%H:%M")
        st.session_state.messages.append({"role": "user", "content": user_input, "ts": now_str})
        render_bubble("user", user_input, now_str)

        with st.spinner("Mencari di internet dan berpikir..."):
            
            chat_history = [msg for msg in st.session_state.messages[:-1]]

            # --- PERBAIKAN 2: Menangkap Error di Tampilan ---
            try:
                # Panggil Agent Executor untuk mendapatkan respons
                response_object = agent_executor.invoke({
                    "input": user_input,
                    "chat_history": chat_history
                })
                response = response_object["output"]
            except Exception as e:
                # Jika terjadi error apapun, tampilkan pesan ramah ini
                response = f"Maaf, saya mengalami sedikit kesulitan. Bisa coba tanyakan yang lain aja? hehe\n\n*(Detail Error:)*"
            
        # Render balasan assistant (bubble)
        now_str = datetime.now().strftime("%H:%M")
        st.session_state.messages.append({"role": "assistant", "content": response, "ts": now_str})
        render_bubble("assistant", response, now_str)

    else:
        # (SEMUA BARIS ASLI DIPERTAHANKAN DAN DIGUNAKAN PADA MODE DEFAULT)
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Mencari di internet dan berpikir..."):
                
                chat_history = [msg for msg in st.session_state.messages[:-1]]

                # --- PERBAIKAN 2: Menangkap Error di Tampilan ---
                try:
                    # Panggil Agent Executor untuk mendapatkan respons
                    response_object = agent_executor.invoke({
                        "input": user_input,
                        "chat_history": chat_history
                    })
                    response = response_object["output"]
                except Exception as e:
                    # Jika terjadi error apapun, tampilkan pesan ramah ini
                    response = f"Maaf, saya mengalami sedikit kesulitan. Bisa coba tanyakan yang lain aja? hehe\n\n*(Detail Error:)*"
                
                st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})