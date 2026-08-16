import os

import dotenv
from langchain_community.graphs import Neo4jGraph

dotenv.load_dotenv("../.env")

neo4j_graph = Neo4jGraph(
    os.getenv("NEO4J_URL", "neo4j://127.0.0.1"),
    os.getenv("NEO4J_USER", "neo4j"),
    os.getenv("NEO4J_PASSWORD", ""),
    enhanced_schema=True,
)
print("structured_schema keys:", neo4j_graph.structured_schema.keys())
print("relationships:", neo4j_graph.structured_schema.get("relationships"))
