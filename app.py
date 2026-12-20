import streamlit as st
import pandas as pd
import plotly.express as px

from main import get_match, extract_statistics

from chains.report_generator import generate_report
from chains.structured_report import generate_structured_report
from chains.statistics_validator import validate_match_statistics


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Football Analytics Copilot",
    page_icon="⚽",
    layout="wide"
)


# --------------------------------------------------
# CACHED DATA FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=3600)
def load_match_data():
    match = get_match()
    stats = extract_statistics(match)

    return match, stats


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("⚽ Football Analytics Copilot")

st.write(
    "Your AI-powered football match analysis assistant."
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Navigation")


if st.sidebar.button("Clear Cache"):
    st.cache_data.clear()
    st.sidebar.success("Cache cleared!")


page = st.sidebar.radio(
    "Select a section",
    ["Dashboard", "Match Analysis", "About"]
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.header("Dashboard")

    st.write("Welcome to Football Analytics Copilot!")

    col1, col2, col3 = st.columns(3)

    col1.metric("AI Engine", "Gemini")
    col2.metric("Data Source", "StatsBomb")
    col3.metric("Project Status", "Development")

    st.info(
        "Navigate to Match Analysis to analyse a football match."
    )


# --------------------------------------------------
# MATCH ANALYSIS
# --------------------------------------------------

elif page == "Match Analysis":

    st.header("Match Analysis")

    st.write(
        "Analyse Argentina vs France from the 2022 FIFA World Cup."
    )

    report_type = st.selectbox(
        "Choose report type",
        [
            "Journalist Report",
            "Tactical Analyst Report",
            "Match Commentary",
            "Structured JSON Report"
        ]
    )

    if st.button("Generate Analysis", type="primary"):

        try:

            # ------------------------------------------
            # STEP 1: LOAD MATCH DATA
            # ------------------------------------------

            with st.spinner("Loading match data..."):

                match, stats = load_match_data()

            home = match["home_team"]["home_team_name"]
            away = match["away_team"]["away_team_name"]


            # ------------------------------------------
            # STEP 2: VALIDATE STATISTICS
            # ------------------------------------------

            validation_data = {
                side: stats[team]
                for side, team in (
                    ("home", home),
                    ("away", away)
                )
                if team in stats
            }

            validation = validate_match_statistics(
                validation_data
            )

            if not validation["valid"]:

                st.error("Statistics validation failed.")

                for error in validation["errors"]:
                    st.write(error)

                st.stop()

            st.success(
                "Statistics successfully validated!"
            )


            # ------------------------------------------
            # STEP 3: DISPLAY MATCH INFORMATION
            # ------------------------------------------

            st.subheader(f"{home} vs {away}")

            score_col1, score_col2, score_col3 = st.columns(3)

            score_col1.metric(
                home,
                match["home_score"]
            )

            score_col2.metric(
                away,
                match["away_score"]
            )

            score_col3.metric(
                "Goal Difference",
                match["home_score"] - match["away_score"]
            )

            st.divider()


            # ------------------------------------------
            # STEP 4: DISPLAY STATISTICS
            # ------------------------------------------

            st.subheader("Match Statistics")

            col1, col2 = st.columns(2)

            with col1:

                st.markdown(f"### {home}")

                st.metric(
                    "Goals",
                    stats[home]["goals"]
                )

                st.metric(
                    "Shots",
                    stats[home]["shots"]
                )

                st.metric(
                    "Expected Goals (xG)",
                    stats[home]["xg"]
                )

                st.metric(
                    "On-ball Event Share",
                    f'{stats[home]["on_ball_event_share"]}%'
                )

            with col2:

                st.markdown(f"### {away}")

                st.metric(
                    "Goals",
                    stats[away]["goals"]
                )

                st.metric(
                    "Shots",
                    stats[away]["shots"]
                )

                st.metric(
                    "Expected Goals (xG)",
                    stats[away]["xg"]
                )

                st.metric(
                    "On-ball Event Share",
                    f'{stats[away]["on_ball_event_share"]}%'
                )

            st.caption(
                "On-ball event share is a proxy based on selected "
                "event types, not official time-based possession."
            )

            st.divider()


            # ------------------------------------------
            # STEP 5: DATA VISUALIZATION
            # ------------------------------------------

            st.subheader("📊 Match Data Visualization")

            chart_data = pd.DataFrame({
                "Team": [home, away],

                "Goals": [
                    stats[home]["goals"],
                    stats[away]["goals"]
                ],

                "Shots": [
                    stats[home]["shots"],
                    stats[away]["shots"]
                ],

                "xG": [
                    stats[home]["xg"],
                    stats[away]["xg"]
                ]
            })


            # Goals comparison

            st.markdown("### ⚽ Goals Comparison")

            fig_goals = px.bar(
                chart_data,
                x="Team",
                y="Goals",
                text="Goals",
                title="Goals Scored"
            )

            st.plotly_chart(
                fig_goals,
                use_container_width=True
            )


            # Shots comparison

            st.markdown("### 🎯 Shots Comparison")

            fig_shots = px.bar(
                chart_data,
                x="Team",
                y="Shots",
                text="Shots",
                title="Total Shots"
            )

            st.plotly_chart(
                fig_shots,
                use_container_width=True
            )


            # Expected goals comparison

            st.markdown("### 📈 Expected Goals (xG)")

            fig_xg = px.bar(
                chart_data,
                x="Team",
                y="xG",
                text="xG",
                title="Expected Goals Comparison"
            )

            st.plotly_chart(
                fig_xg,
                use_container_width=True
            )


            # Combined comparison

            st.markdown("### 📊 Complete Team Comparison")

            st.dataframe(
                chart_data,
                use_container_width=True,
                hide_index=True
            )

            st.divider()


            # ------------------------------------------
            # STEP 6: GENERATE AI REPORT
            # ------------------------------------------

            st.subheader("AI Match Analysis")

            if report_type == "Structured JSON Report":

                with st.spinner(
                    "Generating structured report with Gemini..."
                ):

                    report = generate_structured_report(
                        home,
                        away,
                        stats
                    )

                st.json(
                    report.model_dump()
                )

                st.download_button(
                    "Download JSON Report",
                    data=report.model_dump_json(indent=4),
                    file_name="match_report.json",
                    mime="application/json"
                )

            else:

                report_options = {
                    "Journalist Report": "journalist",
                    "Tactical Analyst Report": "tactical",
                    "Match Commentary": "commentary"
                }

                selected_type = report_options[report_type]

                with st.spinner(
                    "Gemini is analysing the match..."
                ):

                    report = generate_report(
                        home,
                        away,
                        stats,
                        selected_type
                    )

                st.markdown(report)

            st.success(
                "Match analysis completed!"
            )


        except Exception as e:

            st.error(
                f"An error occurred: {e}"
            )


# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About":

    st.header("About This Project")

    st.write("""
    Football Analytics Copilot is an AI-powered football
    match analysis application.

    **Technologies Used**

    - Python
    - StatsBomb Open Data
    - Gemini API
    - LangChain
    - Pydantic
    - Streamlit
    - Pandas
    - Plotly

    **Features**

    - Football match statistics
    - Expected Goals (xG) calculations
    - AI-generated match reports
    - Tactical analysis
    - Structured JSON reports
    - Statistics validation
    - Interactive charts
    """)