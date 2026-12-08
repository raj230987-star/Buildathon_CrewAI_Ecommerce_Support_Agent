import streamlit as st
from frontend import api_client as api
from frontend.components.ui_components import render_page_header
from frontend.session_state import get_chat_history, add_chat_message, clear_chat_history


def submit_query(customer_id, query):
    query = str(query or '').strip()
    if not query or len(query) > 5000:
        st.error('Enter a message of 1–5000 characters.')
        return
    add_chat_message('user', query)
    try:
        with st.spinner('ShopSphere AI is working on your request...'):
            result = api.send_chat_message(customer_id, query)
        if not result.get('success'):
            answer = str(result.get('message') or 'Unable to process your request. Please try again.')
        else:
            answer = str(result.get('response') or 'No reply was returned.')
            if result.get('partial_failure'):
                answer += '\n\nSome services were temporarily unavailable.'
        add_chat_message('assistant', answer[:30000])
    except Exception:
        add_chat_message('assistant', 'The assistant is temporarily unavailable. Please try again.')
    st.rerun()


def render_ai_assistant(customer_id, customer_name):
    render_page_header(title='ShopSphere AI Assistant', subtitle='Shopping, order tracking and customer support powered by CrewAI.', icon='🤖')
    st.caption(f'Customer: {customer_name} · {customer_id}')
    st.info('Demo mode: requests may update your demo cart or support records. No real payments. Email delivery depends on backend configuration.')
    if st.button('Clear conversation', key='chat_input_clear'):
        clear_chat_history()
        st.session_state.pop('voice_draft', None)
        st.session_state.pop('voice_recording', None)
        st.rerun()
    with st.expander('🎙️ Voice assistance'):
        audio = st.audio_input('Record your question', key='voice_recording')
        if st.button('Transcribe recording', key='voice_transcribe', disabled=audio is None):
            try:
                with st.spinner('Transcribing audio...'):
                    result = api.transcribe_audio(audio.getvalue(), filename='recording.wav')
                if result.get('success'):
                    transcript = result.get('transcript') or result.get('text') or ''
                    st.session_state['voice_draft'] = str(transcript)[:5000]
                    if not transcript:
                        st.warning('No speech text returned.')
                else:
                    st.error(str(result.get('message') or 'Transcription failed.'))
            except Exception:
                st.error('Voice transcription is unavailable.')
        with st.form('voice_review_form'):
            draft = st.text_area('Review and edit before sending', key='voice_draft', max_chars=5000)
            voice_send = st.form_submit_button('Send reviewed voice message')
        if voice_send:
            submit_query(customer_id, draft)
    for message in get_chat_history():
        role = message.get('role', 'assistant')
        if role not in ('user', 'assistant'):
            continue
        with st.chat_message(role):
            st.markdown(str(message.get('content', '')), unsafe_allow_html=False)
    query = st.chat_input('Ask about your orders, products or support...', max_chars=5000, key='chat_input_message')
    if query:
        submit_query(customer_id, query)
    st.caption('Conversation history is displayed for this customer. Each request is routed independently to the backend.')
