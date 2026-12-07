import streamlit as st

from modules.ai_chatbot import render_chatbot

st.set_page_config(
    page_title="AI Assistance",
    page_icon="🤖",
    layout="wide",
)

render_chatbot()
