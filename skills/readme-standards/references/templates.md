# Mermaid Diagrams, Shields.io Badges, and `.markdownlint.json`

Reusable Mermaid, Shields.io badge, and `.markdownlint.json` snippets for [SKILL.md](../SKILL.md). For the full end-to-end README skeleton outline, see [template.md](./template.md).

---

## 1. High-Level Architecture Diagram Pattern

```mermaid
%%{init: {
  "theme": "base",
  "themeVariables": {
    "edgeLabelBackground": "transparent",
    "lineColor": "#C7C6F5"
  }
}}%%
graph TD
    subgraph CLI ["Client & CLI Layer"]
        USER["User Input Query<br/>(main.py)"]
        CLI_OUT["Terminal Output Stream<br/>(src/utils/display.py)"]
    end

    subgraph ENGINE ["LangGraph Orchestration Engine (src/core/graph.py)"]
        CORE_NODE["Core Execution Node<br/>(src/core/nodes.py)"]
    end

    subgraph RETRIEVAL_CORE ["Data & Vector Core (src/core/rag.py)"]
        CHROMA_DB[("Chroma Vector Store<br/>(chroma_store/)")]
    end

    subgraph EXTERNAL_TOOLS ["External Tools & Fallback (src/core/tools.py)"]
        EXT_TOOL["DuckDuckGo Search Engine<br/>(DDGS / ddgs.text())"]
    end

    subgraph TELEMETRY ["Telemetry & Observability"]
        LANGSMITH_TRACE["LangSmith Tracing<br/>(LANGCHAIN_TRACING_V2=true)"]
    end

    USER --> CORE_NODE
    CORE_NODE <--> CHROMA_DB
    CORE_NODE --> EXT_TOOL
    CORE_NODE --> CLI_OUT
    ENGINE -.-> LANGSMITH_TRACE

    style CLI fill:#000000,stroke:#7CD6FF,stroke-dasharray: 4 4,color:#7CD6FF
    style ENGINE fill:#000000,stroke:#B5A3FF,color:#B5A3FF
    style RETRIEVAL_CORE fill:#000000,stroke:#80FFEA,color:#80FFEA
    style EXTERNAL_TOOLS fill:#000000,stroke:#FDE6B0,color:#FDE6B0
    style TELEMETRY fill:#000000,stroke:#FFA2B8,color:#FFA2B8

    classDef clientNode fill:#7CD6FF22,stroke:#7CD6FF,color:#F0F0FF;
    classDef orchNode fill:#B5A3FF22,stroke:#B5A3FF,color:#FFFFFF;
    classDef storageNode fill:#80FFEA22,stroke:#80FFEA,color:#F0F0FF;
    classDef toolNode fill:#FDE6B022,stroke:#FDE6B0,color:#FFFFFF;
    classDef teleNode fill:#FEB2D922,stroke:#FEB2D9,color:#FFFFFF;

    class USER,CLI_OUT clientNode;
    class CORE_NODE orchNode;
    class CHROMA_DB storageNode;
    class EXT_TOOL toolNode;
    class LANGSMITH_TRACE teleNode;

    linkStyle default stroke:#aaaaaa,stroke-width:1px;
```

---

## 2. LangGraph State Machine Workflow Diagram Pattern

```mermaid
%%{init: {
  "theme": "base",
  "themeVariables": {
    "edgeLabelBackground": "transparent",
    "lineColor": "#aaaaaa"
  }
}}%%
flowchart TD
    __start__([<p>__start__</p>]):::first

    subgraph CoreSub ["core_workflow (Core Pipeline)"]
        NODE_A["node_a<br/><i>Primary Execution Step</i>"]
    end

    ROUTE_DECISION{route_decision}
    __start__ --> ROUTE_DECISION
    ROUTE_DECISION -->|"execute"| NODE_A

    subgraph FallbackSub ["fallback_workflow (Fallback Augmentation)"]
        FALLBACK_NODE["fallback_node<br/><i>Auxiliary Execution</i>"]
    end

    NODE_A --> ROUTE_FALLBACK{route_fallback}
    ROUTE_FALLBACK -->|"trigger_fallback"| FALLBACK_NODE
    ROUTE_FALLBACK -->|"success"| __end__
    FALLBACK_NODE --> __end__

    __end__([<p>__end__</p>]):::last

    style CoreSub fill:#000000,stroke:#B5A3FF,color:#C7C6F5
    style FallbackSub fill:#000000,stroke:#B5A3FF,color:#C7C6F5

    classDef default fill:#B5A3FF,color:#1e1e2e;
    classDef first fill:#AF87FF,color:#1e1e2e;
    classDef last fill:#AF87FF,color:#1e1e2e;
    classDef decisionNode fill:#FCCEA1,color:#1e1e2e;
    classDef actionNode fill:#B5A3FF,color:#1e1e2e;

    class ROUTE_DECISION,ROUTE_FALLBACK decisionNode;
    class NODE_A,FALLBACK_NODE actionNode;

    linkStyle default stroke:#aaaaaa,stroke-width:1px;
```

---

## 3. Themed Shields.io Badges

```markdown
<!-- Core Technical Stack Badges (URL-encode spaces as %20 and literal hyphens as -- in <model--id>) -->
[![Python 3.14+](https://img.shields.io/badge/python-3.14+-7CD6FF.svg?style=flat&logo=python&logoColor=white&labelColor=0B0B12)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/orchestration-LangGraph-FAB387.svg?style=flat&logo=langchain&logoColor=white&labelColor=0B0B12)](https://github.com/langchain-ai/langgraph)
[![Model](https://img.shields.io/badge/model-<model--id>-B5A3FF.svg?style=flat&logo=googlegemini&logoColor=white&labelColor=0B0B12)](https://aistudio.google.com/)
[![Ruff](https://img.shields.io/badge/code%20style-Ruff-FFE6B0.svg?style=flat&logo=ruff&logoColor=white&labelColor=0B0B12)](https://github.com/astral-sh/ruff)
```

---

## 4. Standard `.markdownlint.json` Configuration

```json
{
  "default": true,
  "MD013": false,
  "MD033": {
    "allowed_elements": [
      "br",
      "i",
      "sub",
      "sup",
      "code",
      "p",
      "div",
      "span",
      "nobr"
    ]
  }
}
```
