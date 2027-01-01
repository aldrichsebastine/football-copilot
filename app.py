import streamlit as st
import pandas as pd
import plotly.express as px

from main import extract_statistics

from chains.report_generator import generate_report
from chains.structured_report import generate_structured_report
from chains.statistics_validator import validate_match_statistics

from chains.data_loader import (
    get_competitions,
    get_seasons,
    get_matches
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Football Analytics Copilot",
    page_icon="assets/fbclogo.png.png",
    layout="wide"
)


# --------------------------------------------------
# CACHED DATA FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=3600)
def load_competitions():
    return get_competitions()


@st.cache_data(ttl=3600)
def load_seasons(competition_id):
    return get_seasons(competition_id)


@st.cache_data(ttl=3600)
def load_matches(competition_id, season_id):
    return get_matches(competition_id, season_id)


@st.cache_data(ttl=3600)
def load_selected_match_stats(match):
    # extract_statistics uses this match's ID to load its event data.
    return extract_statistics(match)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

col_logo, col_title = st.columns(
    [2, 8],
    vertical_alignment="center"
)

with col_logo:
    st.image("assets/fbclogo.png.png", width=100)

with col_title:
    st.title("Football Analytics Copilot")

st.write("Your AI-powered football match analysis assistant.")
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
    st.write("Select a competition, season and match.")

    # Load competitions.
    try:
        competitions = load_competitions()
    except Exception as e:
        st.error(f"Could not load competitions: {e}")
        st.stop()

    if not competitions:
        st.warning("No competitions were returned by StatsBomb.")
        st.stop()

    competition_names = sorted({
        item["competition_name"]
        for item in competitions
    })

    selected_competition = st.selectbox(
        "Select Competition",
        competition_names
    )

    competition_id = next(
        item["competition_id"]
        for item in competitions
        if item["competition_name"] == selected_competition
    )

    # Load seasons for the selected competition.
    try:
        seasons = load_seasons(competition_id)
    except Exception as e:
        st.error(f"Could not load seasons: {e}")
        st.stop()

    if not seasons:
        st.warning("No seasons were found for this competition.")
        st.stop()

    season_names = [
        item["season_name"]
        for item in seasons
    ]

    selected_season = st.selectbox(
        "Select Season",
        season_names
    )

    season_id = next(
        item["season_id"]
        for item in seasons
        if item["season_name"] == selected_season
    )

    # Load matches for the selected competition and season.
    try:
        matches = load_matches(competition_id, season_id)
    except Exception as e:
        st.error(f"Could not load matches: {e}")
        st.stop()

    if not matches:
        st.warning("No matches were found for this competition and season.")
        st.stop()

    # Include date and match ID so repeat fixtures stay distinct.
    match_options = {}

    for match in matches:
        home = match["home_team"]["home_team_name"]
        away = match["away_team"]["away_team_name"]
        match_date = match.get("match_date", "Unknown date")
        match_id = match["match_id"]

        match_label = (
            f"{match_date} | {home} vs {away} | ID {match_id}"
        )
        match_options[match_label] = match

    selected_match_label = st.selectbox(
        "Select Match",
        list(match_options.keys())
    )

    selected_match = match_options[selected_match_label]
    home = selected_match["home_team"]["home_team_name"]
    away = selected_match["away_team"]["away_team_name"]

    st.info(f"Selected Match: {home} vs {away}")
    st.write(f"Date: {selected_match.get('match_date', 'Unknown')}")

    report_type = st.selectbox(
        "Choose Report Type",
        [
            "Journalist Report",
            "Tactical Analyst Report",
            "Match Commentary",
            "Structured JSON Report"
        ]
    )

    if st.button("Generate Analysis", type="primary"):
        try:
            with st.spinner("Loading selected match data..."):
                match = selected_match
                stats = load_selected_match_stats(match)

            home = match["home_team"]["home_team_name"]
            away = match["away_team"]["away_team_name"]

            # Validate the calculated statistics.
            validation_data = {
                "home": stats[home],
                "away": stats[away]
            }

            validation = validate_match_statistics(validation_data)

            if not validation["valid"]:
                st.error("Statistics validation failed.")

                for error in validation["errors"]:
                    st.write(error)

                st.stop()

            st.success("Statistics successfully validated!")

            # Match score.
            st.subheader(f"{home} vs {away}")

            score_col1, score_col2, score_col3 = st.columns(3)

            score_col1.metric(home, match["home_score"])
            score_col2.metric(away, match["away_score"])
            score_col3.metric(
                "Goal Difference",
                match["home_score"] - match["away_score"]
            )

            st.divider()

            # Team statistics.
            st.subheader("Match Statistics")
            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"### {home}")
                st.metric("Goals", stats[home]["goals"])
                st.metric("Shots", stats[home]["shots"])
                st.metric("Expected Goals (xG)", stats[home]["xg"])
                st.metric(
                    "On-ball Event Share",
                    f'{stats[home]["on_ball_event_share"]}%'
                )

            with col2:
                st.markdown(f"### {away}")
                st.metric("Goals", stats[away]["goals"])
                st.metric("Shots", stats[away]["shots"])
                st.metric("Expected Goals (xG)", stats[away]["xg"])
                st.metric(
                    "On-ball Event Share",
                    f'{stats[away]["on_ball_event_share"]}%'
                )

            st.caption(
                "On-ball event share is a proxy based on selected event "
                "types, not official time-based possession."
            )

            st.divider()

            # Charts and comparison table.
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

            st.markdown("### ⚽ Goals Comparison")
            fig_goals = px.bar(
                chart_data,
                x="Team",
                y="Goals",
                text="Goals",
                title="Goals Scored"
            )
            st.plotly_chart(fig_goals, use_container_width=True)

            st.markdown("### 🎯 Shots Comparison")
            fig_shots = px.bar(
                chart_data,
                x="Team",
                y="Shots",
                text="Shots",
                title="Total Shots"
            )
            st.plotly_chart(fig_shots, use_container_width=True)

            st.markdown("### 📈 Expected Goals (xG)")
            fig_xg = px.bar(
                chart_data,
                x="Team",
                y="xG",
                text="xG",
                title="Expected Goals Comparison"
            )
            st.plotly_chart(fig_xg, use_container_width=True)

            st.markdown("### 📊 Complete Team Comparison")
            st.dataframe(
                chart_data,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            # Generate the selected report type.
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

                st.json(report.model_dump())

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

                with st.spinner("Gemini is analysing the match..."):
                    report = generate_report(
                        home,
                        away,
                        stats,
                        selected_type
                    )

                st.markdown(report)

            st.success("Match analysis completed!")

        except Exception as e:
            st.error(f"An error occurred while analysing the match: {e}")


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