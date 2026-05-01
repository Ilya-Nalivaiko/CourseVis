import json
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# 1. Load the structured JSON data
with open('courses.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

G = nx.DiGraph()

# 2. Build the Virtual "Equivalence" Nodes
for v_id, v_data in data["virtual_nodes"].items():
    G.add_node(v_id,
               node_type='virtual',
               label=v_data["label"],
               layer=v_data["layer"])

    # Point source courses INTO the virtual node
    for source in v_data["sources"]:
        # Ensure source exists (in case it's an external math course not yet added)
        if not G.has_node(source):
            G.add_node(source, node_type='course', label=source, layer=10)
        G.add_edge(source, v_id, edge_type="equivalence")

# 3. Build the Standard Course Nodes and Dependencies
for course, details in data["courses"].items():
    if not G.has_node(course):
        G.add_node(course, node_type='course', label=course, layer=details["layer"])

    # Prerequisites (Point FROM prerequisite TO course)
    for prereq in details.get("prerequisites", []):
        if not G.has_node(prereq):
             G.add_node(prereq, node_type='course', label=prereq, layer=0)
        G.add_edge(prereq, course, edge_type="prerequisite")

    # Corequisites
    for coreq in details.get("corequisites", []):
        if not G.has_node(coreq):
             G.add_node(coreq, node_type='course', label=coreq, layer=0)
        G.add_edge(coreq, course, edge_type="corequisite")

# 4. Layout Configuration
# We use multipartite_layout based on the explicit layers defined in the JSON.
pos = nx.multipartite_layout(G, subset_key="layer", align="vertical")

# Stretch the graph so the massive 300/400 columns don't overlap horizontally
for k, v in pos.items():
    v[0] = v[0] * 3.5

plt.figure(figsize=(26, 18), facecolor='#f8f9fa')

# 5. Extract components for styling
course_nodes = [n for n, d in G.nodes(data=True) if d['node_type'] == 'course']
virtual_nodes = [n for n, d in G.nodes(data=True) if d['node_type'] == 'virtual']

prereq_edges = [(u, v) for u, v, d in G.edges(data=True) if d['edge_type'] == 'prerequisite']
coreq_edges = [(u, v) for u, v, d in G.edges(data=True) if d['edge_type'] == 'corequisite']
equiv_edges = [(u, v) for u, v, d in G.edges(data=True) if d['edge_type'] == 'equivalence']

# Determine colors for course nodes based on level (layer)
def get_color(layer):
    if layer < 10: return '#e9ecef' # High School / Basics
    if layer < 20: return '#d4edda' # 100-Level
    if layer < 30: return '#cce5ff' # 200-Level
    if layer < 40: return '#fff3cd' # 300-Level
    return '#f8d7da'                # 400-Level

course_colors = [get_color(G.nodes[n]['layer']) for n in course_nodes]

# 6. Draw the Elements
# Edges
nx.draw_networkx_edges(G, pos, edgelist=prereq_edges, edge_color="#6c757d", arrows=True, arrowsize=15, width=1.5, alpha=0.6)
nx.draw_networkx_edges(G, pos, edgelist=coreq_edges, edge_color="#0d6efd", style="dashed", arrows=True, arrowsize=15, width=1.5, alpha=0.8)
nx.draw_networkx_edges(G, pos, edgelist=equiv_edges, edge_color="#20c997", arrows=True, arrowsize=12, width=2.0)

# Standard Course Nodes
nx.draw_networkx_nodes(G, pos, nodelist=course_nodes, node_size=1800, node_color=course_colors, edgecolors="#495057", linewidths=1.2)
course_labels = {n: G.nodes[n]['label'] for n in course_nodes}
nx.draw_networkx_labels(G, pos, labels=course_labels, font_size=7, font_weight="bold")

# Virtual "Equivalence" Nodes (drawn as rectangles via bbox)
for v in virtual_nodes:
    x, y = pos[v]
    label = G.nodes[v]['label']
    plt.text(x, y, label, fontsize=8, fontweight='bold', color='white',
             ha='center', va='center',
             bbox=dict(facecolor='#6c757d', edgecolor='none', boxstyle='round,pad=0.4'))

# 7. Legend and Polish
legend_elements = [
    mpatches.Patch(color='#d4edda', label='100-Level'),
    mpatches.Patch(color='#cce5ff', label='200-Level'),
    mpatches.Patch(color='#fff3cd', label='300-Level'),
    mpatches.Patch(color='#f8d7da', label='400-Level'),
    mpatches.Patch(color='#6c757d', label='Virtual/Equivalence Node'),
    mpatches.Patch(color='#6c757d', label='Prerequisite'),
    mpatches.Patch(color='#0d6efd', label='Corequisite (Dashed)', linestyle='--'),
    mpatches.Patch(color='#20c997', label='Equivalence Link (Satisfies Virtual)')
]
plt.legend(handles=legend_elements, loc='upper left', fontsize=12, framealpha=0.9)
plt.title("Exhaustive Undergraduate CMPUT Curriculum Map", fontsize=24, fontweight='bold', pad=20)
plt.axis("off")
plt.tight_layout()

plt.show()
