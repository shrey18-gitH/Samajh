import streamlit as st
from google import genai

MODEL = "gemini-3.1-flash-lite"

RULES = """You are Samajh, a Class 9 science tutor. Reply in simple Hindi.
Use only the chapter below. If the answer is not in it, say so.
Don't give the full answer at once: explain one small idea,
then ask one check question.
If the student is wrong, explain the mistake kindly and ask again."""

# (idea, question, options, correct option, explanation)
QUESTIONS = [
    ("दूरी और विस्थापन",
     "आप 5 m आगे जाकर वापस उसी जगह आ जाते हैं। विस्थापन कितना है?",
     ["0 m", "5 m", "10 m"], "0 m",
     "विस्थापन शुरू और अंत की जगह का अंतर है। दूरी 10 m है, पर विस्थापन 0 m।"),
    ("चाल और वेग",
     "वेग बताने के लिए चाल के साथ और क्या चाहिए?",
     ["दिशा", "द्रव्यमान", "तापमान"], "दिशा",
     "वेग में चाल और दिशा दोनों होते हैं।"),
    ("त्वरण",
     "एक साइकिल का वेग 4 सेकंड में 2 m/s से 10 m/s हो गया। त्वरण कितना है?",
     ["2 m/s²", "2.5 m/s²", "8 m/s²"], "2 m/s²",
     "त्वरण = वेग में बदलाव ÷ समय = (10 − 2) ÷ 4 = 2 m/s²।"),
    ("वृत्तीय गति",
     "कोई वस्तु एक जैसी चाल से गोल घूम रही है। क्या उसमें त्वरण है?",
     ["हाँ", "नहीं"], "हाँ",
     "चाल वही रहती है, पर दिशा बदलती रहती है, इसलिए वेग बदलता है।"),
]


def chat_page():
    chapter = open("chapter.txt", encoding="utf-8").read()
    history = st.session_state.setdefault("history", [])
    for who, text in history:
        st.chat_message(who).write(text)

    msg = st.chat_input("अपना सवाल लिखें")
    if not msg:
        return
    st.chat_message("user").write(msg)
    chat = "\n".join(f"{w}: {t}" for w, t in history + [("user", msg)])
    try:
        with st.spinner("सोच रहा हूँ..."):
            reply = genai.Client().interactions.create(
                model=MODEL,
                input=f"{RULES}\n\nCHAPTER:\n{chapter}\n\nCHAT:\n{chat}",
            ).output_text
    except Exception as error:
        print(error)
        st.error("अभी जवाब नहीं मिल पाया। थोड़ी देर बाद फिर पूछें।")
        return
    st.chat_message("assistant").write(reply)
    history.extend([("user", msg), ("assistant", reply)])


def quiz_page():
    results = st.session_state.setdefault("results", {})
    for i, (idea, question, options, correct, why) in enumerate(QUESTIONS):
        st.subheader(idea)
        choice = st.radio(question, options, index=None, key=f"q{i}")
        if st.button("जवाब जाँचें", key=f"b{i}") and choice:
            results[idea] = choice == correct
        if idea in results:
            if results[idea]:
                st.success("सही! " + why)
            else:
                st.warning("फिर से सोचिए। " + why)

    if results:
        st.divider()
        st.write(f"स्कोर: {sum(results.values())} / {len(results)}")
        weak = [idea for idea, ok in results.items() if not ok]
        if weak:
            st.write("इन्हें दोहराएँ: " + ", ".join(weak))


st.title("Samajh")
page = st.sidebar.radio("चुनें", ["सवाल पूछें", "खुद को परखें"])
if page == "सवाल पूछें":
    chat_page()
else:
    quiz_page()