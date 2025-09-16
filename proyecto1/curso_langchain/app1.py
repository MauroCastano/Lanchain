import streamlit as st
from typing import List, Dict, Callable
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import initialize_agent, AgentType, load_tools
from langchain.memory import ConversationBufferMemory
from langchain.schema import SystemMessage, HumanMessage, AIMessage
import os
# Cargar variables de entorno
from dotenv import load_dotenv
load_dotenv()

st.title("Simulador de Debate")
agent_names = st.text_input("Ingresa los nombres de los agentes separados por coma", "Agente 1, Agente 2")
topic = st.text_input("Ingresa el tema del debate", "Tema")
word_limit = st.number_input("Límite de palabras para la descripción", min_value=10, max_value=100, value=50)

if st.button("Comenzar el debate"):
        names = {name.strip():["arxiv", "ddg-search", "wikipedia"] for name in agent_names.split(",")}
        # Descripción de la conversación
        conversation_description = f"Aquí está el tema de la conversación: {topic}\n Los participantes son: {', '.join(names.keys())}"
        st.write(conversation_description)
        agent_descriptor_system_message = SystemMessage(
                content="Puedes agregar detalles a la descripcion del participante de la conversación.")
        
        def generate_agent_description(name):
                agent_specifier_prompt = [
                        agent_descriptor_system_message,
                        HumanMessage(content=f"""{conversation_description}
                            Por favor, responde con una descripcion creativa de {name}, en {word_limit} palabra o menos.
                            Habla directamente a {name}.
                            Dale un punto de vista.
                            No agregues nada más.""")
                ]
                chat_model =ChatGoogleGenerativeAI(
                        model="gemini-2.0-flash-lite",
                        google_api_key=os.getenv("GENAI_API_KEY"),
                        temperature=0.7)
                agent_description = chat_model.invoke(agent_specifier_prompt).content
                return agent_description
        
        agent_descriptions = {name: generate_agent_description(name) for name in names}

        for name, description in agent_descriptions.items():
                st.write(description)

        def generate_system_message(name, description,tools):
            return f"""{conversation_description}
            Tu nombre es {name}.
            Tu descripción es la siguiente: {description}
            Tu objetivo es persuadir a tu interlocutor de tu punto de vista.
            Debes buscar información con tus herramientas para refutar afirmaciones de tu interlocutor.
            Debes citar tus fuentes.
            NO DEBES fabricar citas falsas.
            NO DEBES citar ninguna fuente que no hayas consultado.
            No agregues nada mas
            Deja de hablar en el momento en que termines de hablar desde tu perpectiva.
            Y siempre respondes en español aunque las fuentes estén en inglés.
            """
        agent_system_messages = {
               name: generate_system_message(name, description, tools) 
               for (name, tools), description in zip(names.items(),agent_descriptions.values())
        }

        for name, system_message in agent_system_messages.items():
               st.write(name)
               st.write(system_message)

        topic_specifier_prompt = [
            SystemMessage(content="Puedes hacer un temas mas especifico."),
            HumanMessage(content=f"""{topic}
            Eres el moderador.
            Por favor, haz el tema más especifico.
            Por favor, responde con la pregunta especificada en {word_limit} palabras o menos.
            Habla directamente a los participantes: {*names,}.
            No agregues nada mas.""")
        ]
        chat_model =ChatGoogleGenerativeAI(
                        model="gemini-2.0-flash-lite",
                        google_api_key=os.getenv("GENAI_API_KEY"),
                        temperature=1.0)
        specified_topic = chat_model.invoke(topic_specifier_prompt).content
                
        st.write(f"Tema original:\n{topic}")
        st.write(f"Tema especifico:\n{specified_topic}")