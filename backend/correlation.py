
from collections import defaultdict
from datetime import datetime, timezone


def parse_timestamp(value):
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    except (ValueError, TypeError, AttributeError):
        return None


def safe_confidence(value):
    try:
        return max(0.0, min(float(value), 1.0))
    except (ValueError, TypeError):
        return 0.0


def correlate_incidents(incidents):
    victim_groups = defaultdict(list)
    actor_groups = defaultdict(list)
    account_groups = defaultdict(list)

    for incident in incidents:
        if not isinstance(incident, dict):
            continue

        victim = incident.get("victim_id")
        actor = incident.get("actor_id")
        account = incident.get("account_id")

        if victim:
            victim_groups[victim].append(incident)

        if actor:
            actor_groups[actor].append(incident)

        if account:
            account_groups[account].append(incident)

    results = []

    for victim_id, events in victim_groups.items():

        actors = set()
        accounts = set()
        categories = set()
        confidence_values = []
        timed_events = []

        for event in events:
            actor = event.get("actor_id")
            account = event.get("account_id")
            category = event.get("type")

            if actor:
                actors.add(actor)

            if account:
                accounts.add(account)

            if category:
                categories.add(category)

            confidence_values.append(
                safe_confidence(event.get("confidence"))
            )

            timestamp = parse_timestamp(event.get("timestamp"))

            if timestamp:
                timed_events.append((timestamp, event))

        timed_events.sort(key=lambda item: item[0])

        average_confidence = (
            sum(confidence_values) / len(confidence_values)
            if confidence_values else 0.0
        )

        # Calculate event time gaps.
        time_gaps = []

        for index in range(1, len(timed_events)):
            gap = (
                timed_events[index][0] -
                timed_events[index - 1][0]
            ).total_seconds() / 60

            time_gaps.append(round(gap, 2))

        # Maximum incidents within any rolling 24-hour window.
        burst_count_24h = 0
        left = 0

        for right in range(len(timed_events)):
            while (
                timed_events[right][0] -
                timed_events[left][0]
            ).total_seconds() > 86400:
                left += 1

            burst_count_24h = max(
                burst_count_24h,
                right - left + 1
            )

        chronological_confidence = [
            safe_confidence(event.get("confidence"))
            for _, event in timed_events
        ]

        confidence_trend = (
            round(
                chronological_confidence[-1] -
                chronological_confidence[0], 3
            )
            if len(chronological_confidence) >= 2
            else 0.0
        )

        # Shared entity information.
        shared_actors = sorted(
            actor for actor in actors
            if len(actor_groups[actor]) > 1
        )

        shared_accounts = sorted(
            account for account in accounts
            if len(account_groups[account]) > 1
        )

        # Experimental heuristic score, not a probability.
        event_factor = min(len(events) / 5, 1.0)
        confidence_factor = average_confidence
        category_factor = min(len(categories) / 4, 1.0)
        burst_factor = min(burst_count_24h / 5, 1.0)

        risk_score = min(
            0.35 * event_factor
            + 0.30 * confidence_factor
            + 0.20 * category_factor
            + 0.15 * burst_factor,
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
            "total_events": len(events),
            "actor_clusters": sorted(actors),
            "accounts": sorted(accounts),
            "categories": sorted(categories),
            "average_confidence": round(average_confidence, 2),
            "risk_score": round(risk_score, 3),
            "risk_level": risk_level,
            "chronological_event_ids": [
                event.get("event_id")
                for _, event in timed_events
            ],
            "time_gaps_minutes": time_gaps,
            "burst_count_24h": burst_count_24h,
            "confidence_trend": confidence_trend,
            "shared_actors": shared_actors,
            "shared_accounts": shared_accounts
        })

    return results
