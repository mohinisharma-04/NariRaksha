
from collections import defaultdict
from datetime import datetime, timezone


def parse_timestamp(value):
    """Convert an ISO timestamp into a comparable UTC datetime."""
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    except (ValueError, TypeError, AttributeError):
        return None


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

            try:
                confidence = float(event.get("confidence", 0))
                confidence_values.append(
                    max(0.0, min(confidence, 1.0))
                )
            except (ValueError, TypeError):
                confidence_values.append(0.0)

        average_confidence = (
            sum(confidence_values) / len(confidence_values)
            if confidence_values else 0
        )

        event_count = len(events)

        # Temporal analysis
        timed_events = []

        for event in events:
            event_time = parse_timestamp(event.get("timestamp"))

            if event_time:
                timed_events.append((event_time, event))

        timed_events.sort(key=lambda item: item[0])

        time_gaps = []

        for i in range(1, len(timed_events)):
            gap = (
                timed_events[i][0] - timed_events[i - 1][0]
            ).total_seconds() / 60

            time_gaps.append(round(gap, 2))

        # Maximum incidents within any rolling 24-hour window
        burst_count_24h = 0
        left = 0

        for right in range(len(timed_events)):
            while (
                timed_events[right][0] - timed_events[left][0]
            ).total_seconds() > 86400:
                left += 1

            burst_count_24h = max(
                burst_count_24h,
                right - left + 1
            )

        # Confidence trend across chronological events
        chronological_confidence = []

        for _, event in timed_events:
            try:
                value = float(event.get("confidence", 0))
                chronological_confidence.append(
                    max(0.0, min(value, 1.0))
                )
            except (ValueError, TypeError):
                chronological_confidence.append(0.0)

        confidence_trend = (
            round(
                chronological_confidence[-1]
                - chronological_confidence[0],
                3
            )
            if len(chronological_confidence) >= 2
            else 0.0
        )

        # Existing experimental risk score retained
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
            "risk_level": risk_level,

            # New temporal correlation fields
            "chronological_event_ids": [
                event.get("event_id")
                for _, event in timed_events
            ],
            "time_gaps_minutes": time_gaps,
            "burst_count_24h": burst_count_24h,
            "confidence_trend": confidence_trend
        })

    return results
