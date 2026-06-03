import streamlit as st
from speech_to_text import record_answer
from text_to_speech import speak_text
from evaluate_answer import evaluate_answer
import json 
import random
with open('questions.json', 'r') as f:
    questions_list = json.load(f)

st.title("🎙️ AI Data Science Interview Agent")

question=random.choice(questions_list)['question']
answer=''
feedback=''

if st.button("Ask me a question"):
    st.session_state["current_question"] = question
    speak_text(question)

if "current_question" in st.session_state:
    st.write("Question: ", st.session_state["current_question"])

if st.button("Record your Answer"):
    user_answer = record_answer()
    st.session_state["answer"] = user_answer

user_answer = st.text_input("Or type your answer below and hit enter:")
if user_answer:
    st.session_state["answer"] = user_answer

if "answer" in st.session_state:
    st.write("Your answer : ", st.session_state["answer"])


if st.button("Evaluate your Answer"):
    feedback = evaluate_answer( st.session_state["current_question"], st.session_state["answer"])
    st.session_state["feedback"] = feedback

if "feedback" in st.session_state:
    st.write("AI Feedback: ", st.session_state["feedback"])
    speak_text(st.session_state["feedback"])    
