
from collections import defaultdict


def correlate_incidents(incidents):

    victim_groups = defaultdict(list)

    for incident in incidents:
        victim_id = incident.get("victim_id")

        if victim_id:
            victim_groups[victim_id].append(incident)

    results = []

    for victim_id, events in victim_groups.items():

        actors = set()
        accounts = set()
        categories = set()

        confidence_values = []

        for event in events:
            if event.get("actor_id"):
                actors.add(event["actor_id"])

            if event.get("account_id"):
                accounts.add(event["account_id"])

            if event.get("type"):
                categories.add(event["type"])

            confidence_values.append(
                float(event.get("confidence", 0))
            )

        average_confidence = (
            sum(confidence_values) / len(confidence_values)
            if confidence_values else 0
        )

        event_count = len(events)

        risk_score = min(
            0.45 * (event_count / 5)
            + 0.30 * average_confidence
            + 0.25 * (len(categories) / 4),
            1.0
        )

        if risk_score >= 0.75:
            risk_level = "critical"
        elif risk_score >= 0.50:
            risk_level = "high"
        elif risk_score >= 0.25:
            risk_level = "medium"
        else:
            risk_level = "low"

        results.append({
            "victim_id": victim_id,
            "total_events": event_count,
            "actor_clusters": sorted(actors),
            "accounts": sorted(accounts),
            "categories": sorted(categories),
            "average_confidence": round(
                average_confidence, 2
            ),
            "risk_score": round(risk_score, 3),
            "risk_level": risk_level
        })

    return results
