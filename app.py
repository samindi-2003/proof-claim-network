import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import streamlit as st
from model import draw_values, simulate, summarise, scenarios

COLORS = ["#c9c9c9", "#d1495b", "#1d4e89"]
LABELS = ["Has not heard", "Passing it on", "Stopped"]

st.set_page_config(page_title="Who has heard the proof claim?", layout="wide")
st.title("Who has heard the proof claim?")

N0, S00, p0, k0 = draw_values()
with st.sidebar:
    st.caption("Defaults come from index number 17279.")
    N = st.slider("Mathematicians (N)", 150, 400, N0)
    S0 = st.slider("Know it at the start (S0)", 1, 5, S00)
    p = st.slider("Chance a contact passes it on (p)", 0.25, 0.55, p0, 0.01)
    k = st.slider("Contacts per day (k)", 3, 9, k0)
    seed = st.number_input("Run number", 0, 9999, 0)

heard, G, states = simulate(N, S0, p, k, 2 * k0, seed, keep_states=True)
day = st.slider("Day", 0, len(states) - 1, len(states) - 1) if len(states) > 1 else 0

@st.cache_data
def layout(N, k0, seed):
    return nx.spring_layout(simulate(N, 1, 0.3, 3, 2 * k0, seed)[1], seed=1)

pos, state = layout(N, k0, seed), states[day]
left, right = st.columns([3, 2])
with left:
    fig, ax = plt.subplots(figsize=(7, 6))
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.08)
    for s in range(3):
        nx.draw_networkx_nodes(G, pos, list(np.flatnonzero(state == s)), node_size=35,
                               node_color=COLORS[s], label=LABELS[s], ax=ax)
    ax.legend(loc="upper left")
    ax.axis("off")
    st.pyplot(fig)
with right:
    st.metric(f"Heard by day {day}", f"{heard[day]} of {N} ({heard[day] / N:.0%})")
    fig, ax = plt.subplots(figsize=(5, 3.5))
    ax.plot(heard, color=COLORS[2], label="Heard")
    ax.axhline(0.75 * N, ls="--", color=COLORS[1], label="75% of N")
    ax.axvline(day, color="grey", lw=1)
    ax.set(xlabel="Day", ylabel="Mathematicians", ylim=(0, N))
    ax.legend()
    st.pyplot(fig)

st.subheader("What changes the outcome more, p or k?")

@st.cache_data
def compare(N, S0, p, k, degree):
    return {name: summarise(N, S0, pp, kk, degree, runs=500)
            for name, (pp, kk) in scenarios(p, k).items()}

results = compare(N, S0, p, k, 2 * k0)
st.table([{"Case": name, "Runs reaching 75%": f"{r['reach75']:.1%}",
           "Never hear (average)": f"{r['never_mean']:.1f}"} for name, r in results.items()])
fig, ax = plt.subplots(figsize=(8, 3))
for (name, r), style in zip(results.items(), ["-", "--", ":"]):
    ax.plot(r["curve"], style, label=name)
ax.set(xlabel="Day", ylabel="Average number heard")
ax.legend()
st.pyplot(fig)
st.caption("The table and this chart average 500 runs. The answers in the report use 2000.")
