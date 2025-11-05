import streamlit as st
import numpy as np
import pandas as pd
import altair as alt


def logistic(T, theta, beta):
    return 1.0 / (1.0 + np.exp(-beta * (T - theta)))


def simulate_tipping(start_year, end_year, T_target, x0, params):
    years = np.arange(start_year, end_year + 1)
    n = len(years)
    T_path = np.linspace(0.0, T_target, n)

    xS = np.zeros(n)
    xG = np.zeros(n)
    xA = np.zeros(n)
    xS[0], xG[0], xA[0] = x0

    thetaS, thetaG, thetaA = params["thetaS"], params["thetaG"], params["thetaA"]
    betaS, betaG, betaA = params["betaS"], params["betaG"], params["betaA"]
    tauS, tauG, tauA = params["tauS"], params["tauG"], params["tauA"]
    alphaGS, alphaAG = params["alphaGS"], params["alphaAG"]

    for t in range(n - 1):
        T = T_path[t]

        TS_eff = T
        TG_eff = T + alphaGS * xS[t]
        TA_eff = T + alphaAG * xG[t]

        targetS = logistic(TS_eff, thetaS, betaS)
        targetG = logistic(TG_eff, thetaG, betaG)
        targetA = logistic(TA_eff, thetaA, betaA)

        xS[t + 1] = xS[t] + (1.0 / tauS) * (targetS - xS[t])
        xG[t + 1] = xG[t] + (1.0 / tauG) * (targetG - xG[t])
        xA[t + 1] = xA[t] + (1.0 / tauA) * (targetA - xA[t])

    xS = np.clip(xS, 0.0, 1.0)
    xG = np.clip(xG, 0.0, 1.0)
    xA = np.clip(xA, 0.0, 1.0)

    df = pd.DataFrame(
        {
            "Year": years,
            "DeltaT": T_path,
            "Sea ice": xS,
            "Greenland": xG,
            "AMOC": xA,
        }
    )
    return df


def tipping_year(series, years, threshold=0.5):
    above = np.where(series >= threshold)[0]
    if len(above) == 0:
        return None
    return int(years[above[0]])


st.set_page_config(page_title="Tipping Cascades Toy Model", layout="wide")

st.title("Tipping Cascades Toy Model")
st.markdown(
    "Three idealised climate tipping elements with a simple cascade: "
    "Arctic sea ice → Greenland → AMOC."
)

with st.sidebar:
    st.header("Forcing and time horizon")
    start_year = st.number_input("Start year", value=2020, step=1)
    end_year = st.number_input("End year", value=2100, step=1)
    if end_year <= start_year:
        end_year = start_year + 10
    T_target = st.select_slider(
        "Warming in end year (°C)", options=[1.5, 2.0, 3.0], value=2.0
    )

    st.header("Coupling strengths")
    alphaGS = st.slider("Sea ice → Greenland coupling", 0.0, 1.0, 0.4, 0.05)
    alphaAG = st.slider("Greenland → AMOC coupling", 0.0, 1.0, 0.6, 0.05)

    with st.expander("Advanced parameters"):
        st.subheader("Threshold temperatures (°C)")
        thetaS = st.slider("Sea ice threshold", 0.0, 3.0, 1.0, 0.05)
        thetaG = st.slider("Greenland threshold", 0.0, 4.0, 1.6, 0.05)
        thetaA = st.slider("AMOC threshold", 0.0, 4.0, 2.1, 0.05)

        st.subheader("Steepness parameters")
        betaS = st.slider("Sea ice steepness", 1.0, 10.0, 5.0, 0.5)
        betaG = st.slider("Greenland steepness", 1.0, 10.0, 6.0, 0.5)
        betaA = st.slider("AMOC steepness", 1.0, 10.0, 7.0, 0.5)

        st.subheader("Relaxation times (years)")
        tauS = st.slider("Sea ice relaxation", 1, 50, 5, 1)
        tauG = st.slider("Greenland relaxation", 5, 100, 20, 1)
        tauA = st.slider("AMOC relaxation", 10, 150, 50, 1)

x0 = (0.0, 0.0, 0.0)
params = {
    "thetaS": thetaS,
    "thetaG": thetaG,
    "thetaA": thetaA,
    "betaS": betaS,
    "betaG": betaG,
    "betaA": betaA,
    "tauS": float(tauS),
    "tauG": float(tauG),
    "tauA": float(tauA),
    "alphaGS": alphaGS,
    "alphaAG": alphaAG,
}

df = simulate_tipping(start_year, end_year, T_target, x0, params)

left, right = st.columns([2, 1])

with left:
    st.subheader("Tipping element trajectories")
    df_melt = df.melt(
        id_vars=["Year"],
        value_vars=["Sea ice", "Greenland", "AMOC"],
        var_name="Element",
        value_name="State",
    )
    chart_states = (
        alt.Chart(df_melt)
        .mark_line()
        .encode(
            x="Year:Q",
            y=alt.Y("State:Q", scale=alt.Scale(domain=[0, 1])),
            color="Element:N",
        )
        .properties(height=350)
    )
    st.altair_chart(chart_states, use_container_width=True)

    st.subheader("Global mean temperature path")
    chart_T = (
        alt.Chart(df)
        .mark_line()
        .encode(
            x="Year:Q",
            y=alt.Y("DeltaT:Q", title="ΔT (°C)"),
        )
        .properties(height=200)
    )
    st.altair_chart(chart_T, use_container_width=True)

with right:
    st.subheader("Tipping summary")
    years = df["Year"].values
    yS = tipping_year(df["Sea ice"].values, years)
    yG = tipping_year(df["Greenland"].values, years)
    yA = tipping_year(df["AMOC"].values, years)

    col1, col2 = st.columns(2)
    col1.metric("Sea ice tipped", "Yes" if yS is not None else "No")
    col2.metric("Year", yS if yS is not None else "–")

    col3, col4 = st.columns(2)
    col3.metric("Greenland tipped", "Yes" if yG is not None else "No")
    col4.metric("Year", yG if yG is not None else "–")

    col5, col6 = st.columns(2)
    col5.metric("AMOC tipped", "Yes" if yA is not None else "No")
    col6.metric("Year", yA if yA is not None else "–")

    st.markdown(
        "State values are in the range 0–1, where 0 means intact and 1 means fully "
        "transformed. An element is counted as tipped when its state first exceeds 0.5."
    )
