from pydantic import BaseModel, Field


class TeamStats(BaseModel):
    goals: int = Field(description="Number of goals scored")
    shots: int = Field(description="Total shots")
    xg: float = Field(description="Total expected goals")


class MatchReport(BaseModel):
    match_summary: str = Field(
        description="A short summary of the match"
    )

    home_team: str
    away_team: str

    home_stats: TeamStats
    away_stats: TeamStats

    key_insights: list[str] = Field(
        description="Important insights supported by the statistics"
    )

    conclusion: str = Field(
        description="A balanced final conclusion"
    )