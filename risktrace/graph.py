"""Small, deterministic, case-scoped directed graph evidence retrieval."""
from collections import deque

def neighborhood(case_id, nodes, edges, *, max_hops=2, max_nodes=40, max_edges=80):
    """Traverse in both directions within one time step, preserving edge direction.

    Nodes is a mapping of ID to time step; edges are (source, target) pairs.
    Case membership determines the only permitted snapshot. Limits are inclusive.
    """
    if case_id not in nodes:
        raise KeyError('Unknown or inaccessible case')
    if not 0 <= max_hops <= 2 or not 1 <= max_nodes <= 40 or not 0 <= max_edges <= 80:
        raise ValueError('Invalid retrieval limits')
    same_window = {node for node, t in nodes.items() if t == nodes[case_id]}
    allowed = sorted(set((a, b) for a, b in edges if a in same_window and b in same_window))
    adjacent = {node: set() for node in same_window}
    for a, b in allowed:
        adjacent[a].add(b)
        adjacent[b].add(a)
    seen = {case_id}
    queue = deque([(case_id, 0)])
    truncated = False
    while queue:
        node, depth = queue.popleft()
        if depth == max_hops:
            continue
        for neighbor in sorted(adjacent[node]):
            if neighbor in seen:
                continue
            if len(seen) >= max_nodes:
                truncated = True
                continue
            seen.add(neighbor)
            queue.append((neighbor, depth + 1))
    selected = [(a, b) for a, b in allowed if a in seen and b in seen]
    if len(selected) > max_edges:
        truncated = True
    return {'case_id':case_id, 'time_step':nodes[case_id], 'nodes':sorted(seen),
            'edges':[{'source':a, 'target':b, 'evidence_id':f'flow:{a}:{b}'} for a,b in selected[:max_edges]],
            'truncated':truncated}
