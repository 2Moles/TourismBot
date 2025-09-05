import streamlit as st
import requests

st.set_page_config(page_title="ChatBot", page_icon="🤖", layout="wide")

st.title("Meghalaya Tourism ChatBot")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state["messages"] = []

n8n_url = "http://localhost:5678/webhook/e8e70700-653a-4d98-a429-1b6d4bdd460c"


# Display chat history
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask me anything..."):
    # Add user message
    st.session_state["messages"].append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    # Call n8n webhook
    try:
        response = requests.post(n8n_url, json={"question": prompt}, timeout=30)

        if response.status_code == 200:
            try:
                # ✅ If response is JSON with {"output": "..."}
                data = response.json()
                if isinstance(data, list) and "output" in data[0]:
                    bot_reply = data[0]["output"]
                elif isinstance(data, dict) and "output" in data:
                    bot_reply = data["output"]
                else:
                    bot_reply = str(data)
            except Exception:
                # ✅ If response is plain text
                bot_reply = response.text.strip()
        else:
            bot_reply = f"⚠️ Error {response.status_code}: {response.text}"

    except Exception as e:
        bot_reply = f"❌ Request failed: {str(e)}"

    # Show bot reply
    with st.chat_message("assistant"):
        st.markdown(bot_reply)

    # Save bot reply
    st.session_state["messages"].append({"role": "assistant", "content": bot_reply})
