"""
Monte Carlo Risk Simulation
Performs probabilistic risk simulation with multiple iterations.
"""

import random
import numpy as np
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class SimulationResult:
    """Result of a Monte Carlo simulation."""
    iterations: int
    risk_score_distribution: List[float]
    delay_probability_distribution: List[float]
    cost_overrun_distribution: Optional[List[float]] = None
    best_case: Dict[str, float] = None
    worst_case: Dict[str, float] = None
    most_likely: Dict[str, float] = None
    percentiles: Dict[str, Dict[str, float]] = None
    confidence_intervals: Dict[str, Dict[str, float]] = None
    
    def __post_init__(self):
        """Calculate statistics if distributions are available."""
        if self.risk_score_distribution:
            self.best_case = {
                "risk_score": min(self.risk_score_distribution),
                "delay_probability": min(self.delay_probability_distribution) if self.delay_probability_distribution else 0
            }
            self.worst_case = {
                "risk_score": max(self.risk_score_distribution),
                "delay_probability": max(self.delay_probability_distribution) if self.delay_probability_distribution else 0
            }
            self.most_likely = {
                "risk_score": np.median(self.risk_score_distribution),
                "delay_probability": np.median(self.delay_probability_distribution) if self.delay_probability_distribution else 0
            }
            
            # Calculate percentiles
            self.percentiles = {
                "risk_score": {
                    "p10": np.percentile(self.risk_score_distribution, 10),
                    "p25": np.percentile(self.risk_score_distribution, 25),
                    "p50": np.percentile(self.risk_score_distribution, 50),
                    "p75": np.percentile(self.risk_score_distribution, 75),
                    "p90": np.percentile(self.risk_score_distribution, 90)
                },
                "delay_probability": {
                    "p10": np.percentile(self.delay_probability_distribution, 10),
                    "p25": np.percentile(self.delay_probability_distribution, 25),
                    "p50": np.percentile(self.delay_probability_distribution, 50),
                    "p75": np.percentile(self.delay_probability_distribution, 75),
                    "p90": np.percentile(self.delay_probability_distribution, 90)
                }
            }
            
            # Calculate 95% confidence intervals
            self.confidence_intervals = {
                "risk_score": {
                    "lower": np.percentile(self.risk_score_distribution, 2.5),
                    "upper": np.percentile(self.risk_score_distribution, 97.5),
                    "mean": np.mean(self.risk_score_distribution),
                    "std": np.std(self.risk_score_distribution)
                },
                "delay_probability": {
                    "lower": np.percentile(self.delay_probability_distribution, 2.5),
                    "upper": np.percentile(self.delay_probability_distribution, 97.5),
                    "mean": np.mean(self.delay_probability_distribution),
                    "std": np.std(self.delay_probability_distribution)
                }
            }


class MonteCarloSimulator:
    """
    Monte Carlo simulator for probabilistic risk assessment.
    Performs multiple iterations with random variations to generate distributions.
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the Monte Carlo simulator.
        
        Args:
            seed: Random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
    
    def simulate_risk(
        self,
        base_risk_score: float,
        base_delay_probability: float,
        risk_variability: float = 0.15,  # 15% variability
        delay_variability: float = 0.20,  # 20% variability
        iterations: int = 1000
    ) -> SimulationResult:
        """
        Perform Monte Carlo simulation for risk assessment.
        
        Args:
            base_risk_score: Base risk score (0-100)
            base_delay_probability: Base delay probability (0-100)
            risk_variability: Variability factor for risk score (0-1)
            delay_variability: Variability factor for delay probability (0-1)
            iterations: Number of simulation iterations
            
        Returns:
            SimulationResult: Simulation results with distributions
        """
        risk_scores = []
        delay_probabilities = []
        
        for _ in range(iterations):
            # Add random variation to risk score
            risk_variation = np.random.normal(0, base_risk_score * risk_variability)
            simulated_risk = max(0, min(100, base_risk_score + risk_variation))
            risk_scores.append(simulated_risk)
            
            # Add random variation to delay probability
            delay_variation = np.random.normal(0, base_delay_probability * delay_variability)
            simulated_delay = max(0, min(100, base_delay_probability + delay_variation))
            delay_probabilities.append(simulated_delay)
        
        return SimulationResult(
            iterations=iterations,
            risk_score_distribution=risk_scores,
            delay_probability_distribution=delay_probabilities
        )
    
    def simulate_with_factors(
        self,
        base_risk_score: float,
        base_delay_probability: float,
        risk_factors: Dict[str, float],
        iterations: int = 1000
    ) -> SimulationResult:
        """
        Perform Monte Carlo simulation with specific risk factors.
        
        Args:
            base_risk_score: Base risk score
            base_delay_probability: Base delay probability
            risk_factors: Dictionary of risk factors and their variability
                e.g., {"market_risk": 0.2, "technical_risk": 0.15}
            iterations: Number of simulation iterations
            
        Returns:
            SimulationResult: Simulation results
        """
        risk_scores = []
        delay_probabilities = []
        
        for _ in range(iterations):
            # Calculate risk score with factor variations
            total_risk = base_risk_score
            for factor, variability in risk_factors.items():
                variation = np.random.normal(0, base_risk_score * variability)
                total_risk += variation
            
            simulated_risk = max(0, min(100, total_risk))
            risk_scores.append(simulated_risk)
            
            # Delay probability correlates with risk
            delay_correlation = 0.7  # 70% correlation
            delay_base = base_delay_probability
            delay_adjustment = (simulated_risk - base_risk_score) * delay_correlation
            simulated_delay = max(0, min(100, delay_base + delay_adjustment))
            delay_probabilities.append(simulated_delay)
        
        return SimulationResult(
            iterations=iterations,
            risk_score_distribution=risk_scores,
            delay_probability_distribution=delay_probabilities
        )
    
    def simulate_scenario_impact(
        self,
        base_risk_score: float,
        base_delay_probability: float,
        scenario_impact: Dict[str, float],
        iterations: int = 1000
    ) -> SimulationResult:
        """
        Simulate impact of specific scenario changes.
        
        Args:
            base_risk_score: Base risk score
            base_delay_probability: Base delay probability
            scenario_impact: Dictionary of scenario impacts
                e.g., {"budget_cut_20pct": -5.0, "team_reduction": 8.0}
            iterations: Number of simulation iterations
            
        Returns:
            SimulationResult: Simulation results
        """
        risk_scores = []
        delay_probabilities = []
        
        # Calculate deterministic impact
        deterministic_risk_change = sum(scenario_impact.values())
        adjusted_risk = base_risk_score + deterministic_risk_change
        
        for _ in range(iterations):
            # Add uncertainty around the adjusted risk
            uncertainty = np.random.normal(0, 5.0)  # 5 point uncertainty
            simulated_risk = max(0, min(100, adjusted_risk + uncertainty))
            risk_scores.append(simulated_risk)
            
            # Delay probability adjustment
            delay_change = deterministic_risk_change * 0.6  # 60% correlation
            adjusted_delay = base_delay_probability + delay_change
            delay_uncertainty = np.random.normal(0, 3.0)
            simulated_delay = max(0, min(100, adjusted_delay + delay_uncertainty))
            delay_probabilities.append(simulated_delay)
        
        return SimulationResult(
            iterations=iterations,
            risk_score_distribution=risk_scores,
            delay_probability_distribution=delay_probabilities
        )

