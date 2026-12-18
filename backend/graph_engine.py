
import networkx as nx


def build_risk_graph(incidents):
    graph = nx.MultiGraph()

    for event in incidents:
        if not isinstance(event, dict):
            continue

        victim = event.get("victim_id")
        actor = event.get("actor_id")
        account = event.get("account_id")
        event_id = event.get("event_id")

        if not all([victim, actor, account, event_id]):
            continue

        timestamp = event.get("timestamp")
        category = event.get("type")
        confidence = event.get("confidence", 0)

        metadata = {
            "event_id": event_id,
            "timestamp": timestamp,
            "category": category,
            "confidence": confidence
        }

        graph.add_node(victim, node_type="victim")
        graph.add_node(actor, node_type="actor")
        graph.add_node(account, node_type="account")

        graph.add_node(
            event_id,
            node_type="event",
            **metadata
        )

        graph.add_edge(
            victim, event_id,
            key=f"{event_id}_victim",
            relation="reported_event",
            **metadata
        )

        graph.add_edge(
            event_id, actor,
            key=f"{event_id}_actor",
            relation="associated_actor",
            **metadata
        )

        graph.add_edge(
            actor, account,
            key=f"{event_id}_account",
            relation="associated_account",
            **metadata
        )

        graph.add_edge(
            event_id, account,
            key=f"{event_id}_linked",
            relation="linked_account",
            **metadata
        )

    return graph


def graph_summary(graph):
    return {
        "total_nodes": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges(),

        "connected_components": nx.number_connected_components(
            nx.Graph(graph)
        ),

        "nodes": [
            {
                "id": node,
                "type": data.get("node_type"),
                "timestamp": data.get("timestamp"),
                "category": data.get("category"),
                "confidence": data.get("confidence")
            }
            for node, data in graph.nodes(data=True)
        ],

        "edges": [
            {
                "source": source,
                "target": target,
                "relation": data.get("relation"),
                "event_id": data.get("event_id"),
                "timestamp": data.get("timestamp"),
                "category": data.get("category"),
                "confidence": data.get("confidence")
            }
            for source, target, data in graph.edges(data=True)
        ]
    }
