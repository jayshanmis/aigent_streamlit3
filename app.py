import streamlit as st
import requests
import json

# Page configuration
st.set_page_config(
    page_title="GenAI Retrevia Agent",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 GenAI Retrevia Agent")
st.markdown("Ask the agent anything — powered by your Databricks serving endpoint.")

token = st.secrets["DATABRICKS_TOKEN"]

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    token = st.text_input("API Token", type="password", value=token)
    endpoint_url = st.text_input(
        "Endpoint URL",
        value="https://dbc-0726d26f-3749.cloud.databricks.com/serving-endpoints/agents_isa632_7474656346303369-shanz3-getstarted_genai_retrevia/invocations"
    )

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Type your message here..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Send request to serving endpoint
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            payload = {
                "input": [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ]
            }

            try:
                response = requests.post(endpoint_url, headers=headers, json=payload)

                if response.status_code == 200:
                    result = response.json()
                    # Extract the assistant's text from the response
                    output = result.get("output", [])
                    if output:
                        content_list = output[0].get("content", [])
                        assistant_text = content_list[0].get("text", "No response.") if content_list else "No response."
                    else:
                        assistant_text = "No response received."
                else:
                    assistant_text = f"Error {response.status_code}: {response.text}"

            except Exception as e:
                assistant_text = f"Request failed: {str(e)}"

            st.markdown(assistant_text)

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": assistant_text})
