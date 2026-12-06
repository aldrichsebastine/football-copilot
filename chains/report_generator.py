import json
import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI


load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    raise ValueError("Gemini API key not found! Add GOOGLE_API_KEY to your .env file.")

model = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    temperature=0.2,
    google_api_key=API_KEY,
)
parser = StrOutputParser()


journalist_prompt = PromptTemplate.from_template("""
You are an experienced football journalist. Write a professional, engaging
match report of approximately 180 words.

MATCH: {home_team} vs {away_team}
STATISTICS: {statistics}

Start with a headline, introduce the result, discuss both teams' attacking
performance, compare shots and expected goals (xG), and finish with a conclusion.
Use only the supplied information. Do not invent statistics, goalscorers, or
match events. Do not call on-ball event share official possession.
""")

tactical_prompt = PromptTemplate.from_template("""
You are a professional football data analyst. Analyze the match using the
sections below, in approximately 200 words.

MATCH: {home_team} vs {away_team}
STATISTICS: {statistics}

1. Match overview and result
2. Attacking performance: compare shots
3. Chance quality: compare xG
4. On-ball event-share proxy: explain that it is not official possession
5. Statistical interpretation and final verdict

Use only supplied statistics. Do not invent player performances, formations,
passing accuracy, or possession time. Higher xG indicates greater accumulated
expected scoring probability, not guaranteed goals. State when the data does not
support a tactical conclusion.
""")

commentary_prompt = PromptTemplate.from_template("""
You are an enthusiastic football commentator. Create an energetic match recap
of approximately 150 words using the supplied information.

MATCH: {home_team} vs {away_team}
STATISTICS: {statistics}

Open with an engaging line, mention the final score, describe the attacking
numbers, compare xG, and end with a strong conclusion. Do not invent goals,
players, incidents, or fictional moments.
""")


REPORT_PROMPTS = {
    "journalist": journalist_prompt,
    "tactical": tactical_prompt,
    "commentary": commentary_prompt,
}


def generate_report(home_team, away_team, statistics, report_type="journalist"):
    """Generate a match report in the selected style."""
    if report_type not in REPORT_PROMPTS:
        raise ValueError(
            f"Invalid report type: {report_type!r}. "
            f"Choose one of: {', '.join(REPORT_PROMPTS)}."
        )

    chain = REPORT_PROMPTS[report_type] | model | parser
    return chain.invoke(
        {
            "home_team": home_team,
            "away_team": away_team,
            "statistics": json.dumps(statistics, indent=2),
        }
    )
