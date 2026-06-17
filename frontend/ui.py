import streamlit as st
import requests
import uuid

API_URL = "http://backend:8000"  

st.set_page_config(page_title="NG12 Clinical Agent", layout="wide")
st.title("🏥 NG12 Cancer Risk Assessor & Chat")

tab1, tab2 = st.tabs(["Patient Assessor", "Guideline Chat"])

#TAB 1: Assessor 
with tab1:
    st.header("Risk Assessment")
    patient_id = st.text_input("Enter Patient ID (e.g., PT-101)", "PT-101")
    
    if st.button("Assess Risk"):
        with st.spinner("Analyzing records and guidelines..."):
            try:
                res = requests.post(f"{API_URL}/assess", json={"patient_id": patient_id})
                if res.status_code == 200:
                    data = res.json()
                    st.subheader(f"Result for {patient_id}")
                    st.info(data["risk_assessment"]) # Depending on LLM output parsing
                    st.markdown(f"**Reasoning:**\n{data['reasoning']}")
                    
                    with st.expander("View Citations"):
                        for cit in data["citations"]:
                            st.write(f"**Page {cit['page']}**: {cit['excerpt']}")
                else:
                    st.error(f"Error: {res.text}")
            except Exception as e:
                st.error(f"Connection failed: {e}")

#TAB 2: Chat
with tab2:
    st.header("Conversational Search")
    
    if "session_id" not in st.session_state:
        st.session_state["session_id"] = str(uuid.uuid4())[:8]
        st.session_state["messages"] = []

    st.caption(f"Session ID: {st.session_state['session_id']}")

    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if "citations" in msg:
                with st.expander("Sources"):
                    for c in msg["citations"]:
                        st.write(f"📄 Page {c['page']}: {c['excerpt']}")

    prompt = st.chat_input("Ask about NG12 guidelines...")
    if prompt:
        # Add user message to UI
        st.session_state["messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        # Call API
        with st.spinner("Thinking..."):
            try:
                payload = {
                    "session_id": st.session_state["session_id"],
                    "message": prompt
                }
                res = requests.post(f"{API_URL}/chat", json=payload)
                if res.status_code == 200:
                    data = res.json()
                    answer = data["answer"]
                    citations = data["citations"]
                    
                    st.session_state["messages"].append({
                        "role": "assistant", 
                        "content": answer,
                        "citations": citations
                    })
                    with st.chat_message("assistant"):
                        st.write(answer)
                        with st.expander("Sources"):
                            for c in citations:
                                st.write(f"📄 Page {c['page']}: {c['excerpt']}")
                else:
                    st.error("API Error")
            except Exception as e:
                st.error(f"Connection error: {e}")