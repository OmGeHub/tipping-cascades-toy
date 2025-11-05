# Tipping Cascades Toy Model

This is a minimal interactive Streamlit app that mimics a tiny integrated assessment
style model with three climate tipping elements and simple cascades:

- Arctic sea ice
- Greenland ice sheet
- Atlantic Meridional Overturning Circulation (AMOC)

Each element is represented by a continuous state in [0, 1], where 0 means intact
and 1 means fully transformed or collapsed. Global mean temperature rises linearly
over time, and each element responds through a smooth S-shaped (logistic) tipping
curve around a threshold temperature. Cascades are implemented by letting upstream
elements effectively increase the forcing on downstream ones.

The model is purely pedagogical and not calibrated to real-world data.

## 1. Installation

You need Python 3.9+ and the following packages:

- streamlit
- numpy
- pandas
- altair

Install them with:

```bash
pip install streamlit numpy pandas altair
```

## 2. Running the app

From the folder that contains `app.py`, run:

```bash
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`). Open it in your
browser to interact with the model.

## 3. How to use the interface

- Choose start and end year and the global warming level in the end year (1.5, 2.0
  or 3.0 °C).
- Adjust the coupling sliders:
  - Sea ice → Greenland affects how much sea ice loss pushes Greenland towards
    its own tipping.
  - Greenland → AMOC affects how much Greenland tipping pushes the AMOC.
- Open the “Advanced parameters” section to change:
  - Threshold temperatures
  - Steepness of the logistic curves
  - Relaxation times (how fast each element moves towards its target state)

The main panel shows:

- Time series of the three elements’ states (0–1).
- The temperature trajectory.
- A summary of whether each element tipped, and in which year (first crossing of
  0.5 on the state scale).

## 4. Academic disclaimer

The model is intentionally simple:

- It is not a forecast or a calibrated physical model.
- Parameters are illustrative and only meant to explore qualitative behaviour.
- The goal is to visualise how smooth tipping dynamics and simple cascades can be
  represented in a tractable toy framework for teaching and discussion.
