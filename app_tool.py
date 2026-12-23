from agentic_chatbot_tool_backend import chatbot, get_all_threads
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import streamlit as st
import uuid


def generate_thread_id():  # generate new id for each convo
    return str(uuid.uuid4())

# add nw thread to convo list


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


def reset_chat():
    st.session_state['thread_id'] = generate_thread_id()  # create new thread
    st.session_state['message_history'] = []  # reset message history
    # store the new thread amongst all other threads
    add_thread(st.session_state['thread_id'])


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

if st.sidebar.button('New Chat'):  # create new chat from the sidebar
    reset_chat()
    st.rerun()  # force ui to re-render


for thread_id in st.session_state['chat_threads'][::-1]:
    messages = load_conversation(thread_id)
    if st.sidebar.button(str(thread_id), key=thread_id):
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

    # Use a mutable holder so the generator can set/modify it

    with st.chat_message("assistant"):
        status_holder = {"box": None}
        def ai_only_stream():
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages",
            ):
                # Lazily create & update the SAME status container when any tool runs
                if isinstance(message_chunk, ToolMessage):
                    tool_name = getattr(message_chunk, "name", "tool")
                    if status_holder["box"] is None:
                        status_holder["box"] = st.status(
                            f"🔧 Using `{tool_name}` …", expanded=True
                        )
                    else:
                        status_holder["box"].update(
                            label=f"🔧 Using `{tool_name}` …",
                            state="running",
                            expanded=True,
                        )

                # Stream ONLY assistant tokens
                if isinstance(message_chunk, AIMessage):
                    content = message_chunk.content

                    if isinstance(content, str):
                        if content:
                            yield content
                    elif isinstance(content, list):
                        for block in content:
                            if isinstance(block, str):
                                yield block
                            elif isinstance(block, dict) and block.get("type") == "text":
                                text = block.get("text", "")
                                if text:
                                    yield text

        ai_message = st.write_stream(ai_only_stream())

        # Finalize only if a tool was actually used
        if status_holder["box"] is not None:
            status_holder["box"].update(
                label="✅ Tool finished", state="complete", expanded=False
            )

    # Save the complete assistant response in Streamlit session state
    st.session_state["message_history"].append({
        "role": "assistant",
        "content": ai_message
    })
