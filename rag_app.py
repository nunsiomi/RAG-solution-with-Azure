import streamlit as st
from openai import AzureOpenAI
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Azure endpoint details ---
ENDPOINT_URL = os.getenv("AZURE_OPENAI_ENDPOINT")
DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT")  # renamed for clarity
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-05-01-preview")


print("Endpoint URL:", ENDPOINT_URL)
print("Deployment Name:", DEPLOYMENT_NAME)
print("API Key (first 6 chars):", API_KEY[:6] + "..." if API_KEY else "❌ NOT FOUND")
print("API Version:", API_VERSION)


# Initialize Azure OpenAI client
client = AzureOpenAI(
    azure_endpoint=ENDPOINT_URL,
    api_key=API_KEY,
    api_version=API_VERSION,  
)

# --- Streamlit UI ---
st.set_page_config(page_title="WHO HIV Assistant", page_icon="🧬", layout="wide")
st.title("🧬 WHO HIV Case Definition Assistant")
st.markdown("Ask questions based on the *WHO Case Definitions of HIV* document.")

# Maintain chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are an AI assistant specialized in helping users find accurate information from the document titled "
                "“WHO Case Definitions of HIV for Surveillance and Revised Clinical Staging and Immunological "
                "Classification of HIV-Related Disease in Adults and Children.” Always ground your responses in the "
                "content of this document. If the information is not covered in the document, clearly state that it is "
                "not available instead of generating unsupported answers. Provide concise, clear, and medically accurate explanations."}
    ]

# Display past messages
for msg in st.session_state.messages:
    if msg["role"] != "system":
        st.chat_message(msg["role"]).write(msg["content"])

# Chat input
if prompt := st.chat_input("Ask me anything..."):
    # Save user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    # Send request to Azure OpenAI
    completion = client.chat.completions.create(
        model=DEPLOYMENT_NAME,  
        messages=st.session_state.messages,
        max_tokens=512,
        temperature=0.7,
    )

    # Extract assistant reply
    reply = completion.choices[0].message.content

    # Save & display assistant reply
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)

    # Clear chat button
if st.button("🧹 Clear chat"):
    st.session_state.messages = []
    st.success("Chat history cleared! Start fresh by asking a new question.")
