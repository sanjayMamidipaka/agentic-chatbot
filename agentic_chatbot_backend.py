from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()
llm = ChatOpenAI(model='gpt-6-astra')


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def chat_node(state: ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {'messages': [response]}


checkpoint = MemorySaver()

graph = StateGraph(ChatState)
graph.add_node('chat_node', chat_node)

graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

chatbot = graph.compile(checkpointer=checkpoint)

# initial_state = {
#     'messages': [HumanMessage(content='What is object oriented programming?')]
# }

# messages = []
# thread_id = '1'  # unique id akin to a user

# while True:
#     human = input('what do you want to ask?')
#     if human.strip().lower() in ['exit', 'bye', 'quit']:
#         break

#     config = {'configurable': {'thread_id': thread_id}}
#     messages.append(HumanMessage(content=human))
#     initial_state = {'messages': messages}
#     response = chatbot.invoke(
#         {'messages': [HumanMessage(content=human)]}, config)
#     print(response['messages'][-1].content[:500])