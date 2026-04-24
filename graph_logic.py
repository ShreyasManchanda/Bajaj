import re
from collections import defaultdict
from typing import Any, DefaultDict, Dict, List, Optional, Set, Tuple

VALID_EDGE = re.compile(r"^[A-Z]->[A-Z]$")


def parse_edge(entry: str) -> Optional[Tuple[str, str]]:
    normalized = entry.strip()
    if not VALID_EDGE.fullmatch(normalized):
        return None
    parent, child = normalized[0], normalized[3]
    if parent == child:
        return None
    return parent, child


def normalize_edges(
    entries: List[str],
) -> Tuple[DefaultDict[str, List[str]], Set[str], Set[str], List[str], List[str]]:
    children_by_parent: DefaultDict[str, List[str]] = defaultdict(list)
    child_nodes: Set[str] = set()
    all_nodes: Set[str] = set()
    seen_edges: Set[str] = set()
    duplicate_edges: List[str] = []
    duplicate_marked: Set[str] = set()
    invalid_entries: List[str] = []

    for raw in entries:
        normalized = raw.strip()
        parsed = parse_edge(normalized)
        if parsed is None:
            invalid_entries.append(normalized)
            continue

        parent, child = parsed
        edge_key = f"{parent}->{child}"

        if edge_key in seen_edges:
            if edge_key not in duplicate_marked:
                duplicate_edges.append(edge_key)
                duplicate_marked.add(edge_key)
            continue
        seen_edges.add(edge_key)

        # First parent wins for multi-parent inputs.
        if child in child_nodes:
            continue

        children_by_parent[parent].append(child)
        child_nodes.add(child)
        all_nodes.update((parent, child))

    return children_by_parent, child_nodes, all_nodes, invalid_entries, duplicate_edges


def get_connected_components(
    all_nodes: Set[str], children_by_parent: Dict[str, List[str]]
) -> List[Set[str]]:
    undirected: DefaultDict[str, Set[str]] = defaultdict(set)
    for parent, children in children_by_parent.items():
        for child in children:
            undirected[parent].add(child)
            undirected[child].add(parent)
    for node in all_nodes:
        undirected.setdefault(node, set())

    components: List[Set[str]] = []
    visited: Set[str] = set()

    for start in sorted(all_nodes):
        if start in visited:
            continue
        component: Set[str] = set()
        stack: List[str] = [start]
        while stack:
            current = stack.pop()
            if current in component:
                continue
            component.add(current)
            stack.extend(sorted(undirected[current] - component, reverse=True))
        visited.update(component)
        components.append(component)
    return components


def component_has_cycle(component: Set[str], children_by_parent: Dict[str, List[str]]) -> bool:
    visited: Set[str] = set()
    active_path: Set[str] = set()

    def dfs(node: str) -> bool:
        visited.add(node)
        active_path.add(node)
        for child in children_by_parent.get(node, []):
            if child not in component:
                continue
            if child not in visited:
                if dfs(child):
                    return True
            elif child in active_path:
                return True
        active_path.remove(node)
        return False

    for node in sorted(component):
        if node not in visited and dfs(node):
            return True
    return False


def build_tree(node: str, children_by_parent: Dict[str, List[str]]) -> Dict[str, Any]:
    return {child: build_tree(child, children_by_parent) for child in children_by_parent.get(node, [])}


def get_depth(node: str, children_by_parent: Dict[str, List[str]]) -> int:
    children = children_by_parent.get(node, [])
    if not children:
        return 1
    return 1 + max(get_depth(child, children_by_parent) for child in children)


def analyze_hierarchies(
    children_by_parent: Dict[str, List[str]], child_nodes: Set[str], all_nodes: Set[str]
) -> List[Dict[str, Any]]:
    hierarchies: List[Dict[str, Any]] = []
    for component in get_connected_components(all_nodes, children_by_parent):
        roots = sorted(node for node in component if node not in child_nodes)
        root = roots[0] if roots else min(component)

        if component_has_cycle(component, children_by_parent):
            hierarchies.append({"root": root, "tree": {}, "has_cycle": True})
            continue

        hierarchies.append(
            {
                "root": root,
                "tree": {root: build_tree(root, children_by_parent)},
                "depth": get_depth(root, children_by_parent),
            }
        )

    return sorted(hierarchies, key=lambda item: item["root"])


def build_summary(hierarchies: List[Dict[str, Any]]) -> Dict[str, Any]:
    tree_groups = [h for h in hierarchies if "has_cycle" not in h]
    cycle_groups = [h for h in hierarchies if "has_cycle" in h]

    largest_tree_root = ""
    if tree_groups:
        best_tree = sorted(tree_groups, key=lambda h: (-h["depth"], h["root"]))[0]
        largest_tree_root = best_tree["root"]

    return {
        "total_trees": len(tree_groups),
        "total_cycles": len(cycle_groups),
        "largest_tree_root": largest_tree_root,
    }
