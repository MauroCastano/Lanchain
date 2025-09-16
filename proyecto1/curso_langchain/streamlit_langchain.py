import streamlit as st
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv
load_dotenv()

def obtenerRespuestaLlama(input_text, no_words, blog_style):
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash-lite",
        google_api_key=os.getenv("GENAI_API_KEY"),
        temperature=0.7,
        max_new_tokens=2048)
    

    template = """Eres un experto en SEO, necesito que crees un blog, con el siguiente estilo {blog_style},
    sobre el tema {input_text} en un máximo de {no_words} palabra, en español."""

    prompt = PromptTemplate(input_variables=['blog_style',
                                             'input_text',
                                             'no_words'],
                            template=template)

    prompt_formateado = prompt.format(blog_style=blog_style,input_text=input_text,no_words=no_words)

    chain = llm|StrOutputParser()

    response = chain.invoke(prompt_formateado)

    return response

st.header("Generado de Blogs")

texto_entrada = st.text_input("Ingresa el tema del blog")

col1, col2 = st.columns([6,4])

with col1:
    num_palabras = st.text_input("Ingresa el numero de palabras")

with col2:
    estilo_blog = st.selectbox('Estilo de Blog',
                                   ('Casual','Negocios','Para desarrolladores de Python',
                                    'Para desarrolladores de Java'),
                                    index=0)
    
submit = st.button("Generar Blog")

if submit:
    if not texto_entrada:
        st.error("Ingrese el tema del blog")
    elif not num_palabras.isdigit():
        st.error("Ingresa un número válida de palabra deseados para el blog.")
    else:
        num_palabras = int(num_palabras)
        # if estilo_blog == 'Para desarrolladores de Python' or 'Para desarrolladores de Java':
        #     estilo_blog = estilo_blog + " (incluye el código)"
        st.write(obtenerRespuestaLlama(texto_entrada, num_palabras, estilo_blog))