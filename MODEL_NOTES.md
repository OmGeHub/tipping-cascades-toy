# Toy Model Documentation: Three-Element Tipping Cascade

This document explains how the Streamlit toy model works. It is a simple toy
model to show the idea of climate tipping points and cascades. It is **not**
a realistic climate model and it is **not** calibrated to real data.

The model has three idealised climate elements:

1. Arctic sea ice
2. Greenland ice sheet
3. Atlantic Meridional Overturning Circulation (AMOC)

Each element has a continuous state in the range [0, 1]:

- 0 means intact, stable, close to the pre‑industrial state.
- 1 means fully transformed or collapsed.

You can think of the state as an index of how far the element has moved along
its tipping pathway. It is not a directly observed variable.

---

## 1. Forcing: global mean temperature

Time runs from a chosen start year `t0` to an end year `t_end`
(for example 2020–2100).

Global mean temperature increase (relative to the start year) follows a simple
linear path:

`DeltaT(t) = DeltaT_target * (t - t0) / (t_end - t0)`

where:

- `t0` is the start year,
- `t_end` is the end year,
- `DeltaT_target` is the warming in the end year (1.5, 2.0 or 3.0 °C).

At the start: `DeltaT(t0) = 0`.  
At the end: `DeltaT(t_end) = DeltaT_target`.

The temperature path is fixed from the start. There is no feedback from the
tipping elements back to global temperature. This keeps the forcing simple and
lets us focus on how the three elements respond.

---

## 2. Local tipping response: logistic curves

Each element `i` (sea ice S, Greenland G, AMOC A) reacts to an effective
temperature, written as `DeltaT_i_eff(t)`.

For a given effective temperature `T`, the "target" or preferred state of
element `i` is given by a smooth S‑shaped (logistic) curve:

`L_i(T) = 1 / ( 1 + exp( -beta_i * (T - theta_i) ) )`

where:

- `theta_i` is the threshold temperature for element `i`,
- `beta_i` is a steepness parameter.

Interpretation:

- If `T` is well below `theta_i`, then `L_i(T) ~ 0`: the element wants to remain intact.
- If `T` is well above `theta_i`, then `L_i(T) ~ 1`: the element wants to be tipped.
- Around `T ≈ theta_i`, the transition from 0 to 1 is smooth, not a sharp jump.

The logistic curve is just a convenient way to represent a tipping‑like
response with a gradual transition.

---

## 3. State dynamics and relaxation times

The actual state `x_i(t)` of each element does not jump directly to the
target value `L_i(T)`. Instead, it moves gradually towards it over time.

In discrete time, the state update for each element is:

`x_i(t+1) = x_i(t) + (1/tau_i) * ( L_i( DeltaT_i_eff(t) ) - x_i(t) )`

where `tau_i` is a relaxation time (in years) for element `i`.

- Large `tau_i` → slow response (the element has a lot of inertia).
- Small `tau_i` → fast response (the element adapts quickly to its target).

If the effective temperature `DeltaT_i_eff` were constant, `x_i(t)` would
gradually approach the logistic curve `L_i`. Under a warming trend, the target
`L_i` itself moves upward and the element tries to follow with some delay.

After each update, states are clipped to the interval [0, 1] so they never
leave the intended range.

---

## 4. Cascades: simple one‑way couplings

The model has a simple chain of influence:

`Sea ice  ->  Greenland  ->  AMOC`

The idea is that when an upstream element tips, it increases the stress on the
downstream element and makes it easier to tip.

This is implemented using **effective temperatures** for Greenland and the AMOC:

- Sea ice:

  `DeltaT_S_eff(t) = DeltaT(t)`

- Greenland:

  `DeltaT_G_eff(t) = DeltaT(t) + alpha_GS * x_S(t)`

- AMOC:

  `DeltaT_A_eff(t) = DeltaT(t) + alpha_AG * x_G(t)`

Here:

- `x_S(t)` is the state of sea ice,
- `x_G(t)` is the state of Greenland,
- `alpha_GS` controls how strongly sea ice affects Greenland,
- `alpha_AG` controls how strongly Greenland affects the AMOC.

Interpretation:

- If `alpha_GS = 0`, Greenland only feels the global temperature and there is
  no cascade from sea ice.
- If `alpha_GS` is large, then as sea ice tips (`x_S` increases) it adds extra
  effective warming to Greenland and pushes it closer to its own threshold.

The same logic applies for `alpha_AG` and the link from Greenland to the AMOC.

These couplings are a very simple way to represent cascades. They do not try to
reproduce detailed physical mechanisms. They only capture the basic idea that
tipping in one element can move another element closer to its tipping point.

---

## 5. Parameters and typical default values

The app exposes the main parameters so you can see how behaviour changes.

### Thresholds (in °C)

- Sea ice threshold: `theta_S`
- Greenland threshold: `theta_G`
- AMOC threshold: `theta_A`

Typical values:

- `theta_S ≈ 1.0` °C
- `theta_G ≈ 1.6` °C
- `theta_A ≈ 2.1` °C

### Steepness parameters (dimensionless)

- Sea ice steepness: `beta_S`
- Greenland steepness: `beta_G`
- AMOC steepness: `beta_A`

Typical values:

- `beta_S ≈ 5`
- `beta_G ≈ 6`
- `beta_A ≈ 7`

Larger `beta` values produce sharper transitions around the threshold.

### Relaxation times (in years)

- Sea ice relaxation: `tau_S`
- Greenland relaxation: `tau_G`
- AMOC relaxation: `tau_A`

Typical values:

- `tau_S ≈ 5` years
- `tau_G ≈ 20` years
- `tau_A ≈ 50` years

### Coupling strengths

- Sea ice → Greenland: `alpha_GS` in [0, 1]
- Greenland → AMOC: `alpha_AG` in [0, 1]

Larger `alpha` values make cascades stronger. When upstream elements tip, they
add more effective warming downstream.

All of these values are illustrative. They are chosen to produce clear tipping
behaviour within a typical simulation window, not to represent real‑world
thresholds or timescales.

---

## 6. Outputs shown in the app

At each time step, the app stores:

- The year
- Global temperature increase `DeltaT(t)`
- State of sea ice `x_S(t)`
- State of Greenland `x_G(t)`
- State of AMOC `x_A(t)`

The app shows two main plots:

1. **Tipping element trajectories**: the three state variables from 0 to 1 over time.
2. **Global mean temperature path**: the linear warming path from 0 to `DeltaT_target`.

The app also computes a simple "tipping year" for each element: the first year
when its state crosses a threshold, by default 0.5:

- If `x_i(t)` first becomes greater than or equal to 0.5 in year `Y`, then the
  model reports `Y` as the tipping year for element `i`.

This is a crude indicator, but it gives a clear way to summarise when each
element tips under the chosen scenario and parameter set.

---

## 7. How to describe the model

This toy model can be summarised as follows:

- It represents three climate elements as simple state variables between 0 and 1
  that move smoothly with global warming.
- It uses logistic curves to represent how each element responds to temperature
  around a threshold.
- It adds a basic cascade structure where tipping in sea ice makes tipping in
  Greenland easier, and tipping in Greenland makes tipping in the AMOC easier.
- It lets you explore how changing thresholds, steepness, response speeds and
  coupling strengths affects the timing and order of tipping events for a given
  temperature pathway.

The model is not intended to predict the real climate system. Its value is in
showing, in a clear and simple way, how interacting tipping elements can produce
cascades as global warming increases.
