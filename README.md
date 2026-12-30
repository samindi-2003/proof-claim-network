# Spread of an unchecked proof claim: network model

AM 3038/3084, Modeling Problem 02. Index number: 17279.

## Run
    pip install -r requirements.txt
    python model.py          # reproduces the Q3 numbers (2000 runs per case)
    streamlit run app.py     # dashboard

Numbers were produced with numpy 2.5.4 and networkx 3.7.

## Values
N = 183, S0 = 4, p = 0.42, k = 8

## Model
- Random (Erdős–Rényi) network with on average 2k = 16 links per person.
- S0 random people start as spreaders.
- Each day a spreader contacts up to k of their links, one at a time.
- An unaware contact learns the claim with probability p and spreads from the next day.
- Meeting someone who already knows makes the spreader stop at once.
- A run ends when nobody is spreading.
- In the k + 1 case the network stays the same; only daily contacts change.
