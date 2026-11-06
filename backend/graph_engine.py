
import networkx as nx


def build_risk_graph(incidents):

    graph = nx.Graph()

    for event in incidents:

        victim = event.get("victim_id")
        actor = event.get("actor_id")
        account = event.get("account_id")
        event_id = event.get("event_id")

        if not all([victim, actor, account, event_id]):
            continue

        graph.add_node(victim, node_type="victim")
        graph.add_node(actor, node_type="actor")
        graph.add_node(account, node_type="account")
        graph.add_node(event_id, node_type="event")

        graph.add_edge(victim, event_id, relation="reported_event")
        graph.add_edge(event_id, actor, relation="associated_actor")
        graph.add_edge(actor, account, relation="associated_account")

    return graph


def graph_summary(graph):

    return {
        "total_nodes": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges(),
        "connected_components": nx.number_connected_components(graph),
        "nodes": [
            {
                "id": node,
                "type": data.get("node_type")
            }
            for node, data in graph.nodes(data=True)
        ],
        "edges": [
            {
                "source": source,
                "target": target,
                "relation": data.get("relation")
            }
            for source, target, data in graph.edges(data=True)
        ]
    }
