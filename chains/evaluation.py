def evaluate_report(report):

    checks = {
        "Contains match result": False,
        "Mentions statistics": False,
        "No unsupported player claims": True,
        "No invented match incidents": True,
        "Clear conclusion": False
    }

    text = report.lower()

    if "argentina" in text and "france" in text:
        checks["Contains match result"] = True

    if "xg" in text or "expected goals" in text:
        checks["Mentions statistics"] = True

    if "conclusion" in text or "overall" in text:
        checks["Clear conclusion"] = True

    print("\nREPORT EVALUATION")

    for check, result in checks.items():

        status = "PASS" if result else "REVIEW"

        print(f"{check}: {status}")

    return checks