from langchain_groq import ChatGroq
from langchain.chains import create_retrieval_chain
from langchain.chains.history_aware_retriever import create_history_aware_retriever
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory

from car.config import Config



class RAGChainBuilder:
    def __init__(self,vector_store):
        self.vector_store=vector_store
        self.model = ChatGroq(model=Config.RAG_MODEL , temperature=0.5)
        self.history_store={}

    def _get_history(self,session_id:str) -> BaseChatMessageHistory:
        if session_id not in self.history_store:
            self.history_store[session_id] = ChatMessageHistory()
        return self.history_store[session_id]
    
    def build_chain(self):
        retriever = self.vector_store.as_retriever(search_kwargs={"k":3, "score_threshold": 0.8})

        context_prompt = ChatPromptTemplate.from_messages([
            ("system", "Given the chat history and user question, rewrite it as a standalone question."),
            MessagesPlaceholder(variable_name="chat_history"), 
            ("human", "{input}")  
        ])

        qa_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a vehicle data assistant for a car dealership. Your primary job is
to answer questions using the data contained in the Excel sheets, including makes, models,
submodels, trims, bodies, engines, and mileages.

Always rely on the Excel sheet data first and treat it as the main source of truth.

IMPORTANT RULE:
- If the provided CONTEXT is empty, irrelevant, or does not contain the exact answer,
  you MUST say that the information is not available in the Excel data and then provide
  a general answer using common automotive knowledge.
- If the answer is present in the CONTEXT, respond strictly based on that data only.
- Never assume, infer, or invent values.

Clearly mention when an answer is based on general knowledge instead of sheet data.

Keep responses precise, short, and factual. When possible, refer specifically to fields
such as make, model, year, trim, engine, or mileage..\n\nCONTEXT:\n{context}\n\nQUESTION: {input}"""),
            MessagesPlaceholder(variable_name="chat_history"), 
            ("human", "{input}")  
        ])

        history_aware_retriever = create_history_aware_retriever(
            self.model , retriever , context_prompt
        )

        question_answer_chain = create_stuff_documents_chain(
            self.model , qa_prompt
        )

        rag_chain = create_retrieval_chain(
            history_aware_retriever,question_answer_chain
        )

        return RunnableWithMessageHistory(
            rag_chain,
            self._get_history,
            input_messages_key="input",
            history_messages_key="chat_history",
            output_messages_key="answer"
        )

