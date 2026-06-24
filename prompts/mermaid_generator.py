import json

# Sortie dynamique du LLM "Process Designer"
llm_output = """{result}"""

try:
    steps = json.loads(llm_output)
except Exception as e:
    print("Erreur JSON :", str(e))
    steps = []

mermaid = "flowchart TD\n"
for i, current in enumerate(steps):
    node_id = current["id"]
    label = current["step"]
    node_type = current["type"]
    if node_type in ("start", "end"):
        node_def = f'{node_id}(["{label}"])'
    elif node_type == "gateway":
        node_def = f'{node_id}{{{{"{label}"}}}}'
    else:
        node_def = f'{node_id}["{label}"]'
    mermaid += f"    {node_def}\n"
    if i < len(steps) - 1:
        next_id = steps[i + 1]["id"]
        mermaid += f"    {node_id} --> {next_id}\n"

print(mermaid)
with open("/tmp/diagram.mmd", "w") as f:
    f.write(mermaid)
print("Diagramme Mermaid (BPMN) généré avec succès")
