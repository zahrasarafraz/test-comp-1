# app.py  -  PC Learner
# Run it with:  streamlit run app.py

import os
import streamlit as st
import pandas as pd
from component_info import COMPONENTS
from quiz_data import QUIZZES

# ------------------------------------------------------------
# 1. PAGE SETUP
# ------------------------------------------------------------
st.set_page_config(page_title="PC Learner", page_icon="🖥️", layout="wide")

# Load our custom look (colors, cards, fonts) from styles.css
with open("styles.css") as css_file:
    st.markdown("<style>" + css_file.read() + "</style>", unsafe_allow_html=True)

# Load our list of parts from the CSV file into a pandas table (DataFrame)
parts = pd.read_csv("components.csv")


# ------------------------------------------------------------
# 2. BUDGET SPLIT  (what % of the money goes to each part)
#    Each row adds up to 1.00 (= 100%)
# ------------------------------------------------------------
BUDGET_SPLIT = {
    "Gaming": {
        "CPU": 0.20, "GPU": 0.35, "RAM": 0.08, "Motherboard": 0.11,
        "Storage": 0.10, "PSU": 0.08, "Case": 0.08,
    },
    "Video Editing": {
        "CPU": 0.28, "GPU": 0.22, "RAM": 0.15, "Motherboard": 0.10,
        "Storage": 0.12, "PSU": 0.07, "Case": 0.06,
    },
    "School & Homework": {
        "CPU": 0.30, "GPU": 0.00, "RAM": 0.12, "Motherboard": 0.17,
        "Storage": 0.16, "PSU": 0.12, "Case": 0.13,
    },
    "Everyday & Streaming": {
        "CPU": 0.25, "GPU": 0.10, "RAM": 0.12, "Motherboard": 0.15,
        "Storage": 0.15, "PSU": 0.11, "Case": 0.12,
    },
}


# ------------------------------------------------------------
# 3. THE "BRAIN" - picks parts for a use case and budget
# ------------------------------------------------------------
def build_pc(use_case, budget):
    split = BUDGET_SPLIT[use_case]
    build = {}   # will hold one chosen part per category

    # Step A: for each category, pick the best part we can afford
    for category, share in split.items():
        money_for_part = budget * share
        options = parts[parts["category"] == category]
        affordable = options[options["price"] <= money_for_part]

        if len(affordable) > 0:
            # best score among the parts we can afford
            choice = affordable.sort_values("score").iloc[-1]
        else:
            # nothing fits, so take the cheapest one
            choice = options.sort_values("price").iloc[0]

        build[category] = choice

    # Step B: use leftover money to upgrade parts
    total = sum(choice["price"] for choice in build.values())

    for category, share in split.items():
        if share == 0:
            continue   # skip parts we don't need for this use case

        options = parts[parts["category"] == category].sort_values("score")
        better = options[options["score"] > build[category]["score"]]

        if len(better) > 0:
            next_up = better.iloc[0]
            extra_cost = next_up["price"] - build[category]["price"]
            if total + extra_cost <= budget:
                build[category] = next_up
                total = total + extra_cost

    return build


# ------------------------------------------------------------
# 4. SMALL HELPERS
# ------------------------------------------------------------
def page_header(title, subtitle):
    # The big blue banner at the top of each page (styled in styles.css)
    st.markdown(
        '<div class="hero"><h1>' + title + "</h1><p>" + subtitle + "</p></div>",
        unsafe_allow_html=True,
    )


def info_card(css_class, title, body_html):
    # A coloured card with a small title (colours live in styles.css)
    st.markdown(
        '<div class="info-card ' + css_class + '"><h4>' + title + "</h4>" + body_html + "</div>",
        unsafe_allow_html=True,
    )


def get_api_key():
    # 1st choice: .streamlit/secrets.toml (or the Secrets box on Streamlit Cloud)
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        # 2nd choice: a Codespaces secret, which arrives as an environment variable
        return os.environ.get("GROQ_API_KEY")


# ------------------------------------------------------------
# 5. OPTIONAL BONUS: Ask AI (Groq)
# ------------------------------------------------------------
def ask_ai_box(key):
    with st.expander("Bonus: Ask AI"):
        question = st.text_input("Ask anything about PCs:", key=key)

        if st.button("Ask", key=key + "_button"):
            api_key = get_api_key()
            if not api_key:
                st.warning("No API key found. Add GROQ_API_KEY to .streamlit/secrets.toml")
                return

            try:
                from groq import Groq
                client = Groq(api_key=api_key)
                reply = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {"role": "system",
                         "content": "You explain PC parts to a 15 year old. Keep it short and friendly."},
                        {"role": "user", "content": question},
                    ],
                )
                st.write(reply.choices[0].message.content)
            except Exception as error:
                st.error(f"Something went wrong: {error}")


# ------------------------------------------------------------
# 6. PAGE 1: LEARN
# ------------------------------------------------------------
def show_learn_page():
    page_header(
        "Learn PC Parts",
        "Pick a component, read how it works, then test yourself with its 10-question quiz.",
    )

    # One button per part: "CPU", "GPU", "RAM" ...
    chosen_key = st.radio("Choose a part:", list(COMPONENTS.keys()), horizontal=True)
    info = COMPONENTS[chosen_key]

    # Part title with its icon (styled in styles.css)
    st.markdown(
        '<div class="part-header"><div class="badge">' + info["emoji"] + "</div>"
        "<div><h2>" + info["title"] + "</h2><p>" + info["short"] + "</p></div></div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        info_card("card-blue", "Easy way to think about it", "<p>" + info["analogy"] + "</p>")
        info_card("card-amber", "Fun fact", "<p>" + info["fun_fact"] + "</p>")
    with col2:
        tips = ""
        for tip in info["look_for"]:
            tips = tips + "<li>" + tip + "</li>"
        info_card("card-green", "What to look for", "<ul>" + tips + "</ul>")

    # Show real parts from our CSV for this category
    with st.expander("See example parts from our shop"):
        examples = parts[parts["category"] == chosen_key][["name", "price", "note"]]
        st.dataframe(examples, hide_index=True)

    # ---------------- QUIZ (one quiz per part) ----------------
    st.divider()
    questions = QUIZZES[chosen_key]

    st.subheader(chosen_key + " Quiz")
    st.caption(str(len(questions)) + " questions. Pick one answer for each, then check your score.")

    for i, q in enumerate(questions):
        with st.container(border=True):
            st.radio(
                str(i + 1) + ". " + q["question"],
                q["options"],
                index=None,
                key="quiz_" + chosen_key + "_" + str(i),
            )

    if st.button("Check my answers", type="primary", key="check_" + chosen_key):
        score = 0
        for i, q in enumerate(questions):
            if st.session_state["quiz_" + chosen_key + "_" + str(i)] == q["answer"]:
                score = score + 1

        st.subheader("Your score: " + str(score) + " / " + str(len(questions)))
        st.progress(score / len(questions))

        if score == len(questions):
            st.balloons()
            st.success("Perfect score! You really know your " + chosen_key + ".")
        elif score >= 7:
            st.info("Nice work! Read the review below and try again.")
        else:
            st.warning("Keep going. Read the explanations below and have another go.")

        with st.expander("Review every question", expanded=True):
            for i, q in enumerate(questions):
                picked = st.session_state["quiz_" + chosen_key + "_" + str(i)]
                if picked == q["answer"]:
                    st.markdown("✅ **" + q["question"] + "**")
                else:
                    st.markdown("❌ **" + q["question"] + "**")
                st.caption("Answer: " + q["answer"] + ". " + q["explanation"])

    ask_ai_box("ai_learn")


# ------------------------------------------------------------
# 7. PAGE 2: RECOMMENDATION
# ------------------------------------------------------------
def show_recommend_page():
    page_header(
        "Build My PC",
        "Tell us what you will use it for and how much you can spend. We pick the best parts that fit.",
    )

    col1, col2 = st.columns(2)
    with col1:
        use_case = st.selectbox("What will you use it for?", list(BUDGET_SPLIT.keys()))
    with col2:
        budget = st.slider("Your budget (€)", min_value=600, max_value=2500, value=1000, step=50)

    if st.button("Build my PC", type="primary"):
        build = build_pc(use_case, budget)

        # Turn the build into a list of rows for a nice table
        rows = []
        for category, choice in build.items():
            rows.append({
                "Part": category,
                "Name": choice["name"],
                "Price (€)": int(choice["price"]),
                "Why": choice["note"],
            })

        # Save in session_state so it stays when the page reruns
        st.session_state["rows"] = rows
        st.session_state["budget"] = budget
        st.session_state["use_case"] = use_case

    # Show the result if we have one
    if "rows" in st.session_state:
        rows = st.session_state["rows"]
        saved_budget = st.session_state["budget"]
        table = pd.DataFrame(rows)
        total = int(table["Price (€)"].sum())
        left = saved_budget - total

        st.divider()
        st.header("Your " + st.session_state["use_case"] + " PC")

        m1, m2, m3 = st.columns(3)
        m1.metric("Total price", "€" + str(total))
        m2.metric("Your budget", "€" + str(saved_budget))
        m3.metric("Money left", "€" + str(left))

        st.progress(min(total / saved_budget, 1.0))

        if left < 0:
            st.warning("This is over budget. Try a bigger budget or another use case.")
        else:
            st.success("This build fits your budget.")

        st.dataframe(
            table,
            hide_index=True,
            column_config={"Price (€)": st.column_config.NumberColumn("Price", format="€%d")},
        )

        st.subheader("Where does the money go?")
        st.bar_chart(table.set_index("Part")["Price (€)"], color="#2563EB")

    ask_ai_box("ai_recommend")


# ------------------------------------------------------------
# 8. NAVIGATION  (the sidebar decides which page to show)
# ------------------------------------------------------------
st.sidebar.title("PC Learner")
page = st.sidebar.radio("Go to:", ["Learn PC Parts", "Build My PC"])
st.sidebar.caption("Learn first, then build your dream PC.")

if page == "Learn PC Parts":
    show_learn_page()
else:
    show_recommend_page()
