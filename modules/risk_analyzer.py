
def analyze_privacy_risk(metadata):

    score = 0
    findings = []

    # GPS information
    if "GPS Information" in metadata:

        score += 40

        findings.append({
            "issue": "GPS information detected",
            "risk": "High",
            "recommendation": "Remove GPS coordinates before sharing."
        })

    # Author information
    author = metadata.get("Author", "")

    if author and author != "Not available":

        score += 20

        findings.append({
            "issue": "Author information detected",
            "risk": "Medium",
            "recommendation": "Review personal author information."
        })

    # Camera information
    camera = metadata.get("Model", "")

    if camera:

        score += 15

        findings.append({
            "issue": "Camera device information detected",
            "risk": "Medium",
            "recommendation": "Review device information before sharing."
        })

    # Software information
    software = metadata.get("Software", "")

    if software:

        score += 10

        findings.append({
            "issue": "Software information detected",
            "risk": "Low",
            "recommendation": "Review software metadata."
        })

    score = min(score, 100)

    if score >= 60:
        risk_level = "High"

    elif score >= 30:
        risk_level = "Medium"

    else:
        risk_level = "Low"

    return {
        "score": score,
        "risk_level": risk_level,
        "findings": findings
    }
