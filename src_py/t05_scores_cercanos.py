import pandas as pd


import pandas as pd


def build_filtered_edges(match_scores, k=3, tau=0.95, debug=False):
    """
    Filtra pares con score alto, conserva top-k vecinos por nodo
    y deja solo aristas mutuas.
    """
    high_score_edges = match_scores[
        match_scores["match_score"] >= tau
    ].copy()

    if debug:
        print("match_scores:", match_scores.shape)
        print("high_score_edges:", high_score_edges.shape)

    edges_forward = high_score_edges.rename(
        columns={
            "left_person_id": "node_left",
            "right_person_id": "node_right",
        }
    )[
        ["node_left", "node_right", "match_score"]
    ]

    edges_reverse = high_score_edges.rename(
        columns={
            "left_person_id": "node_right",
            "right_person_id": "node_left",
        }
    )[
        ["node_left", "node_right", "match_score"]
    ]

    edges = pd.concat([edges_forward, edges_reverse], ignore_index=True)

    if debug:
        print("edges:", edges.shape)

    edges = edges.sort_values(
        ["node_left", "match_score"],
        ascending=[True, False]
    ).copy()

    edges["neighbor_rank"] = edges.groupby("node_left").cumcount() + 1

    top_k_edges = edges[
        edges["neighbor_rank"] <= k
    ][["node_left", "node_right", "match_score"]].copy()

    if debug:
        print("top_k_edges:", top_k_edges.shape)
        print(top_k_edges.head())

    mutual_edges = top_k_edges.merge(
        top_k_edges,
        left_on=["node_left", "node_right"],
        right_on=["node_right", "node_left"],
        suffixes=("_a", "_b")
    )

    if debug:
        print("mutual_edges raw:", mutual_edges.shape)

    mutual_edges = mutual_edges[
        ["node_left_a", "node_right_a", "match_score_a"]
    ].rename(
        columns={
            "node_left_a": "node_left",
            "node_right_a": "node_right",
            "match_score_a": "match_score",
        }
    ).sort_values(["node_left", "node_right"]).reset_index(drop=True)

    if debug:
        print("mutual_edges final:", mutual_edges.shape)

    return mutual_edges


def run_filtered_edges(match_scores, k=3, tau=0.95):
    """
    Wrapper que ejecuta el filtrado de aristas.
    """
    return build_filtered_edges(match_scores, k, tau)
