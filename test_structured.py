from chains.structured_report import (
    generate_structured_report,
    save_report_json
)

stats = {
    "home": {
        "goals": 3,
        "shots": 10,
        "xg": 2.5
    },
    "away": {
        "goals": 3,
        "shots": 8,
        "xg": 1.8
    }
}

report = generate_structured_report(
    "Argentina",
    "France",
    stats
)

print(report.model_dump_json(indent=4))

save_report_json(report)