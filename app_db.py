from agentic_chatbot_db_backend import chatbot, get_all_threads
from langchain_core.messages import HumanMessage, AIMessage
import streamlit as st
import uuid

def generate_thread_id(): #generate new id for each convo
    return str(uuid.uuid4())

#add nw thread to convo list
def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def reset_chat():
    st.session_state['thread_id'] = generate_thread_id() #create new thread
    st.session_state['message_history'] = [] #reset message history
    add_thread(st.session_state['thread_id']) #store the new thread amongst all other threads

def load_conversation(thread_id):
    state = chatbot.get_state(
        config={
            'configurable': {
                'thread_id': thread_id
            }
        }
    )
    return state.values.get('messages', [])


CONFIG = {'configurable': {'thread_id': 'thread-1'}}

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = get_all_threads()

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()
    add_thread(st.session_state['thread_id'])

# sidebar threading feature
st.sidebar.title('My Conversations')

st.title('Agentic Chatbot with LangGraph')

if st.sidebar.button('New Chat'): #create new chat from the sidebar
    reset_chat()
    st.rerun() #force ui to re-render


for thread_id in st.session_state['chat_threads'][::-1]:
    messages = load_conversation(thread_id)
    if st.sidebar.button(str(thread_id),key=thread_id):
        st.session_state['thread_id'] = thread_id

        messages = load_conversation(thread_id)
        temp_messages = []

        for message in messages:
            role = ''
            if isinstance(message, HumanMessage):
                role = 'user'
            elif isinstance(message, AIMessage):
                role = 'assistant'
            else:
                continue

            temp_messages.append({
                'role': role,
                'content': message.content
            })

        st.session_state['message_history'] = temp_messages
        st.rerun()

        

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:
    st.session_state['message_history'].append(
        {'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # CONFIG = {
    #     'configurable': {
    #         'thread_id': st.session_state['thread_id']
    #     }
    # }

    CONFIG = {
        'configurable': {'thread_id': st.session_state['thread_id']},
        'metadata': {
            'thread_id': st.session_state['thread_id']
        },
        'run_name': 'chat_trace'
    }

    # response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=CONFIG)

    # ai_message = response['messages'][-1].content
    # st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    # with st.chat_message('assistant'):
    #     st.text(ai_message)

    with st.chat_message('assistant'):
        ai_message = st.write_stream(#write a stream from the chatbot stream
            message_chunk.content for message_chunk, metadata in chatbot.stream( #chatbot stream
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            )
            
            if isinstance(message_chunk, AIMessage)
        
        )


    st.session_state['message_history'].append(
        {'role': 'assistant', 'content': ai_message})
