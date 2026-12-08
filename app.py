import streamlit as st

from Greenput.config import Config
from Greenput.channel import r_max
from Greenput.algorithm import full_power, greenput
from Greenput.simulator import run
from Greenput.experiments import compare, sweep_tmax
from Greenput.plots import tmax_figure, backlog_figure, compare_figure, bill_figure
from Greenput.bill import BillInputs, estimate_bill, savings_vs_tmax

st.set_page_config(page_title="Greenput: Save Energy in Wireless Networks", layout="wide")

MODES = {
    "Fast response (saves a little energy)": 1.0,
    "Balanced (recommended)": 5.0,
    "Maximum saving (data waits longer)": 20.0,
    "Custom (I will choose)": None,
}
LENGTHS = {"Short (quick)": 2000, "Normal": 5000, "Long (more accurate)": 10000}
PLAIN_COLS = {"energy_per_unit": "Energy per unit of data", "avg_power": "Average power used",
              "throughput": "Data delivered per time unit", "avg_delay": "Average waiting time of data"}

# ============================ SIDEBAR ============================
with st.sidebar:
    st.title("Settings")

    st.subheader("Step 1: Describe the network")
    p_max = st.slider("Strongest signal the transmitter can use", 5.0, 50.0, 15.0, 1.0,
                      help="Maximum transmit power. A stronger signal can carry more data per second.")
    capacity = r_max(Config(p_max=p_max))
    st.caption(f"The network can carry up to **{capacity:.2f} data units per time unit**.")
    load = st.slider("How busy is the network? (% of its capacity)", 10, 95, 50, 5,
                     help="How much data arrives compared with what the network can carry. "
                          "Low = quiet network, high = very busy network.")
    arrival = round(load / 100 * capacity, 3)

    st.subheader("Step 2: Choose the power-saving mode")
    mode = st.radio("How long may data wait so that power can be saved?", list(MODES),
                    index=1,
                    help="Greenput saves power by sending data a little slower when the queue is short. "
                         "Allowing data to wait longer saves more energy. This limit is called Tmax.")
    if MODES[mode] is None:
        t_max = st.slider("Waiting-time limit (Tmax, in time units)", 0.0, 30.0, 5.0, 0.5,
                          help="0 = no waiting (same as normal). Larger = more energy saved, more waiting.")
    else:
        t_max = MODES[mode]
        st.caption(f"Data may wait about **{t_max:g} time units** (Tmax = {t_max:g}).")

    length_name = st.select_slider("Test length", list(LENGTHS), value="Normal",
                                   help="How long the simulation runs. Longer is more accurate but slower.")
    n_seeds = st.slider("Number of repeat tests", 1, 10, 5,
                        help="The test is repeated with different random data and averaged, "
                             "so one lucky run does not mislead.")

    st.subheader("Step 3: Electricity cost (optional)")
    st.caption("Enter details of your equipment to see how much money could be saved.")
    n_devices = st.number_input("How many devices? (routers, towers)", min_value=1, value=100, step=1)
    device_watts = st.number_input("Power used by one device (watts)", min_value=0.0, value=20.0, step=1.0)
    hours = st.number_input("Hours it runs per day", min_value=0.0, max_value=24.0, value=24.0, step=1.0)
    tariff = st.number_input("Electricity price (Rs per unit / kWh)", min_value=0.0, value=8.0, step=0.5,
                             help="Take it from your bill: total amount divided by units consumed.")
    share = st.slider("How much of the power is used for sending data? (%)", 0, 100, 50,
                      help="Greenput only reduces the power used for sending data, "
                           "not cooling or other loads.")

    st.subheader("Step 4: Run")
    go = st.button("Run simulation", type="primary", use_container_width=True)
    st.caption("After the first run, results update automatically when you change a setting.")

cfg = Config(p_max=p_max, arrival_rate=arrival, t_max=t_max, n_frames=LENGTHS[length_name])
bill_in = BillInputs(device_watts=device_watts, n_devices=int(n_devices), hours_per_day=hours,
                     tariff=tariff, transmit_share=share / 100)


@st.cache_data(show_spinner=False)
def cached_compare(cfg, n_seeds):
    return compare(cfg, range(n_seeds))


@st.cache_data(show_spinner=False)
def cached_sweep(cfg, n_seeds, values):
    return sweep_tmax(cfg, list(values), range(n_seeds))


@st.cache_data(show_spinner=False)
def cached_run(cfg):
    return run(full_power, cfg), run(greenput, cfg)


# ============================ MAIN PAGE ============================
st.title("Greenput: Save Energy in Wireless Networks")
st.write("Wireless transmitters often send data at full power even when little data is waiting. "
         "**Greenput lowers the power when the queue is short.** This tool shows how much energy "
         "and money that can save, and what it costs in waiting time.")

GLOSSARY = """
| Word | What it means |
|---|---|
| **Transmitter** | The device that sends data wirelessly, for example a router or a mobile tower. |
| **Queue** | Data that is waiting to be sent. |
| **Waiting time (delay)** | How long data waits in the queue before it is sent. |
| **Tmax (waiting-time limit)** | How long data may wait so that power can be saved. Larger Tmax means more saving and more waiting. |
| **Energy per unit of data** | Energy needed to send one unit of data. Lower is better. |
| **Throughput (data delivered)** | How much data gets through per time unit. Greenput keeps it the same. |
| **Time unit** | One standard slot of time in the simulation. |
"""

ran = go or "ran" in st.session_state
if not ran:
    with st.container(border=True):
        st.subheader("How to use this tool")
        st.markdown("1. **Describe the network** on the left (Step 1).\n"
                    "2. **Choose a power-saving mode** (Step 2). Balanced is a good start.\n"
                    "3. *(Optional)* **Enter your electricity details** (Step 3).\n"
                    "4. Press **Run simulation** (Step 4) and read the results here.")
    with st.expander("What do these words mean?", expanded=True):
        st.markdown(GLOSSARY)
    st.info("Press the **Run simulation** button on the left to see the results.")
else:
    st.session_state["ran"] = True
    with st.spinner("Running the simulation, please wait..."):
        summary = cached_compare(cfg, n_seeds)
        values = tuple(sorted(set([0, 1, 2, 5, 10, 20, t_max])))
        sweep = cached_sweep(cfg, n_seeds, values)
        df_full, df_green = cached_run(cfg)

    fp, gp = summary.loc["full_power"], summary.loc["greenput"]
    saving = 100 * (1 - gp["energy_per_unit"] / fp["energy_per_unit"])

    st.caption(f"Current settings: network {load}% busy  |  mode: {mode.split(' (')[0]}  |  "
               f"data may wait up to {t_max:g} time units")

    with st.container(border=True):
        st.subheader("Result in one line")
        if t_max == 0:
            st.write("The waiting limit is 0, so Greenput behaves exactly like the normal method "
                     "and there is no saving. Choose another mode in Step 2.")
        else:
            st.write(f"With Greenput the network uses about **{saving:.0f}% less energy** to deliver the "
                     f"same amount of data. The trade-off: data waits about "
                     f"**{gp['avg_delay']:.1f} time units** on average instead of {fp['avg_delay']:.1f}.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Energy saved", f"{saving:.1f} %", help="How much less energy Greenput uses per unit of data.")
    c2.metric("Energy per unit of data", f"{gp['energy_per_unit']:.2f}",
              f"{gp['energy_per_unit'] - fp['energy_per_unit']:.2f} vs normal", delta_color="inverse",
              help="Lower is better. The change compares Greenput with the normal method.")
    c3.metric("Average waiting time", f"{gp['avg_delay']:.2f}",
              f"{gp['avg_delay'] - fp['avg_delay']:+.2f} vs normal", delta_color="inverse",
              help="How long data waits in the queue. Greenput waits longer; that is the price of saving energy.")
    c4.metric("Data delivered per time unit", f"{gp['throughput']:.2f}",
              f"{gp['throughput'] - fp['throughput']:+.3f} vs normal",
              help="Greenput delivers the same amount of data, so there is no loss of speed overall.")

    tabs = st.tabs(["1. Greenput vs Normal", "2. Effect of the waiting limit", "3. Data waiting in the queue",
                    "4. Numbers", "5. Electricity bill", "Help"])
    with tabs[0]:
        st.caption("Orange is the normal method (always full power). Green is Greenput.")
        st.plotly_chart(compare_figure(summary), use_container_width=True)
    with tabs[1]:
        st.write("Each point is a different waiting-time limit (Tmax). **A larger limit saves more energy "
                 "but makes data wait longer.**")
        st.plotly_chart(tmax_figure(sweep, cfg), use_container_width=True)
    with tabs[2]:
        st.write("This shows how much data is waiting at the start of each time slot. "
                 "The lines stay steady, which means the network is stable.")
        st.plotly_chart(backlog_figure(df_full, df_green), use_container_width=True)
    with tabs[3]:
        cols = list(PLAIN_COLS)
        s1 = summary[cols].rename(columns=PLAIN_COLS).rename(
            index={"full_power": "Normal (always full power)", "greenput": "Greenput (saves power)"})
        s2 = sweep[cols].rename(columns=PLAIN_COLS)
        s2.index.name = "Waiting-time limit (Tmax)"
        st.write("**Greenput compared with the normal method**")
        st.dataframe(s1.round(3))
        st.write("**Results for different waiting-time limits**")
        st.dataframe(s2.round(3))
        st.download_button("Download these results (CSV)", s2.to_csv(), "greenput_results.csv")
    with tabs[4]:
        power_ratio_saved = 1 - gp["avg_power"] / fp["avg_power"]
        res = estimate_bill(bill_in, power_ratio_saved)
        st.write(f"Estimated monthly electricity cost of the transmitters, for the mode you chose "
                 f"(Tmax = {t_max:g}). Change the details in **Step 3** on the left.")
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("Monthly bill without Greenput", f"Rs {res['bill_without']:,.0f}")
        b2.metric("Monthly bill with Greenput", f"Rs {res['bill_with']:,.0f}")
        b3.metric("Money saved per month", f"Rs {res['saved_month']:,.0f}")
        b4.metric("Money saved per year", f"Rs {res['saved_year']:,.0f}")
        st.write(f"Electricity saved: **{res['kwh_saved_month']:,.1f} units (kWh) per month**, which is "
                 f"{res['percent_of_bill_saved']:.1f}% of the total bill. The transmit power saved in the "
                 f"simulation is {100 * power_ratio_saved:.1f}%.")
        sav = savings_vs_tmax(sweep, bill_in).rename(columns={
            "t_max": "Waiting-time limit (Tmax)", "avg_delay": "Average waiting time",
            "power_saved_pct": "Transmit power saved (%)", "saved_month": "Money saved per month (Rs)"})
        st.plotly_chart(bill_figure(savings_vs_tmax(sweep, bill_in)), use_container_width=True)
        st.dataframe(sav.round(2))
        st.caption("This is an estimate from a simulation. Only the power used for sending data is reduced; "
                   "cooling and other loads are not. Real savings depend on how busy the network is.")
    with tabs[5]:
        st.subheader("What do these words mean?")
        st.markdown(GLOSSARY)
        st.subheader("How Greenput works")
        st.write("Data waits in a queue. At the start of each time slot, Greenput checks how much data is waiting. "
                 "If a lot is waiting, it sends at full power so nothing is delayed. If only a little is waiting, "
                 "it sends more slowly at lower power, which uses less energy. The waiting-time limit (Tmax) "
                 "decides when this power saving is used.")
        st.subheader("How to read the results")
        st.markdown("- **Energy saved** should be high.\n"
                    "- **Data delivered** should stay the same as normal.\n"
                    "- **Waiting time** will go up. This is the trade-off.\n"
                    "- Choose the mode that gives a saving you like with a waiting time you can accept.")