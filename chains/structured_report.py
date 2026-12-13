import os
import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from chains.schemas import MatchReport

load_dotenv()

def save_report_json(report, filename="match_report.json"):

    with open(filename, "w", encoding="utf-8") as file:
        file.write(report.model_dump_json(indent=4))

    print(f"Report saved to {filename}")

def generate_structured_report(home_team, away_team, stats):

    model = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        temperature=0
    )

    structured_model = model.with_structured_output(
        MatchReport
    )

    prompt = f"""
    You are a football data analyst.

    Generate a structured football match report.

    Home team: {home_team}
    Away team: {away_team}

    Match statistics:
    {json.dumps(stats, indent=4)}

    Instructions:
    1. Use only the supplied match statistics.
    2. Do not invent goals, shots, xG, or match incidents.
    3. Keep insights supported by the supplied data.
    4. If information is unavailable, do not guess.
    5. Return data matching the required schema.
    """

    result = structured_model.invoke(prompt)

    return result
