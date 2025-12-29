"""
Neo4j Knowledge Graph Manager
Manages knowledge graph operations for risk intelligence and pattern detection.
"""

from typing import Dict, Any, List, Optional
import os
from dataclasses import dataclass


@dataclass
class KnowledgeGraph:
    """Knowledge graph configuration."""
    uri: str = "bolt://localhost:7687"
    user: str = "neo4j"
    password: str = "password"
    database: str = "neo4j"


class Neo4jManager:
    """
    Manages Neo4j knowledge graph operations.
    Handles project-risk relationships, pattern detection, and cross-project learning.
    """
    
    def __init__(self, config: Optional[KnowledgeGraph] = None):
        """
        Initialize Neo4j manager.
        
        Args:
            config: Optional Neo4j configuration
        """
        self.config = config or KnowledgeGraph(
            uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            user=os.getenv("NEO4J_USER", "neo4j"),
            password=os.getenv("NEO4J_PASSWORD", "password"),
            database=os.getenv("NEO4J_DATABASE", "neo4j")
        )
        self.driver = None
        self._initialize_driver()
    
    def _initialize_driver(self):
        """Initialize Neo4j driver if available."""
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(
                self.config.uri,
                auth=(self.config.user, self.config.password)
            )
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
        except ImportError:
            self.driver = None
        except Exception as e:
            print(f"Warning: Could not connect to Neo4j: {e}")
            self.driver = None
    
    def is_available(self) -> bool:
        """Check if Neo4j is available."""
        return self.driver is not None
    
    def create_project_node(
        self,
        project_id: str,
        project_domain: str,
        risk_score: float,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Create a project node in the knowledge graph.
        
        Args:
            project_id: Unique project identifier
            project_domain: Project description
            risk_score: Risk score
            metadata: Optional additional metadata
            
        Returns:
            bool: True if successful
        """
        if not self.is_available():
            return False
        
        try:
            with self.driver.session() as session:
                query = """
                MERGE (p:Project {id: $project_id})
                SET p.domain = $project_domain,
                    p.risk_score = $risk_score,
                    p.created_at = datetime()
                """
                if metadata:
                    for key, value in metadata.items():
                        query += f", p.{key} = ${key}"
                
                params = {
                    "project_id": project_id,
                    "project_domain": project_domain,
                    "risk_score": risk_score,
                    **(metadata or {})
                }
                
                session.run(query, params)
                return True
        except Exception as e:
            print(f"Error creating project node: {e}")
            return False
    
    def create_risk_node(
        self,
        risk_id: str,
        risk_type: str,
        risk_score: float,
        description: str
    ) -> bool:
        """
        Create a risk node in the knowledge graph.
        
        Args:
            risk_id: Unique risk identifier
            risk_type: Type of risk (market, financial, technical, etc.)
            risk_score: Risk score
            description: Risk description
            
        Returns:
            bool: True if successful
        """
        if not self.is_available():
            return False
        
        try:
            with self.driver.session() as session:
                query = """
                MERGE (r:Risk {id: $risk_id})
                SET r.type = $risk_type,
                    r.score = $risk_score,
                    r.description = $description,
                    r.created_at = datetime()
                """
                session.run(query, {
                    "risk_id": risk_id,
                    "risk_type": risk_type,
                    "risk_score": risk_score,
                    "description": description
                })
                return True
        except Exception as e:
            print(f"Error creating risk node: {e}")
            return False
    
    def link_project_to_risk(
        self,
        project_id: str,
        risk_id: str,
        relationship_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Create relationship between project and risk.
        
        Args:
            project_id: Project identifier
            risk_id: Risk identifier
            relationship_data: Optional relationship properties
            
        Returns:
            bool: True if successful
        """
        if not self.is_available():
            return False
        
        try:
            with self.driver.session() as session:
                query = """
                MATCH (p:Project {id: $project_id})
                MATCH (r:Risk {id: $risk_id})
                MERGE (p)-[rel:HAS_RISK]->(r)
                """
                if relationship_data:
                    for key, value in relationship_data.items():
                        query += f" SET rel.{key} = ${key}"
                
                params = {"project_id": project_id, "risk_id": risk_id, **(relationship_data or {})}
                session.run(query, params)
                return True
        except Exception as e:
            print(f"Error linking project to risk: {e}")
            return False
    
    def find_similar_projects(
        self,
        project_domain: str,
        risk_score: float,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find similar projects in the knowledge graph.
        
        Args:
            project_domain: Project description
            risk_score: Risk score
            limit: Maximum number of results
            
        Returns:
            List of similar projects
        """
        if not self.is_available():
            return []
        
        try:
            with self.driver.session() as session:
                query = """
                MATCH (p:Project)
                WHERE abs(p.risk_score - $risk_score) < 20
                RETURN p.id as id, p.domain as domain, p.risk_score as risk_score
                ORDER BY abs(p.risk_score - $risk_score)
                LIMIT $limit
                """
                result = session.run(query, {"risk_score": risk_score, "limit": limit})
                return [dict(record) for record in result]
        except Exception as e:
            print(f"Error finding similar projects: {e}")
            return []
    
    def detect_risk_patterns(self, risk_type: str) -> List[Dict[str, Any]]:
        """
        Detect patterns for a specific risk type.
        
        Args:
            risk_type: Type of risk to analyze
            
        Returns:
            List of detected patterns
        """
        if not self.is_available():
            return []
        
        try:
            with self.driver.session() as session:
                query = """
                MATCH (p:Project)-[:HAS_RISK]->(r:Risk {type: $risk_type})
                WITH r, count(p) as project_count, avg(r.score) as avg_score
                WHERE project_count >= 2
                RETURN r.type as risk_type, 
                       r.description as description,
                       project_count,
                       avg_score
                ORDER BY project_count DESC
                LIMIT 10
                """
                result = session.run(query, {"risk_type": risk_type})
                return [dict(record) for record in result]
        except Exception as e:
            print(f"Error detecting risk patterns: {e}")
            return []
    
    def get_root_cause_analysis(
        self,
        project_id: str
    ) -> Dict[str, Any]:
        """
        Perform root cause analysis for a project.
        
        Args:
            project_id: Project identifier
            
        Returns:
            Dict with root cause analysis
        """
        if not self.is_available():
            return {"error": "Neo4j not available"}
        
        try:
            with self.driver.session() as session:
                query = """
                MATCH (p:Project {id: $project_id})-[:HAS_RISK]->(r:Risk)
                OPTIONAL MATCH (r)-[:CAUSED_BY]->(f:Factor)
                RETURN r.type as risk_type,
                       r.score as risk_score,
                       collect(DISTINCT f.name) as factors
                ORDER BY r.score DESC
                """
                result = session.run(query, {"project_id": project_id})
                risks = [dict(record) for record in result]
                
                return {
                    "project_id": project_id,
                    "risks": risks,
                    "total_risks": len(risks),
                    "high_risk_count": len([r for r in risks if r.get("risk_score", 0) > 70])
                }
        except Exception as e:
            print(f"Error in root cause analysis: {e}")
            return {"error": str(e)}
    
    def close(self):
        """Close Neo4j driver connection."""
        if self.driver:
            self.driver.close()

