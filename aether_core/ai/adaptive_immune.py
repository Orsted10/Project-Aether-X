"""
AETHER-X Adaptive Immune System
AI Self-Training and Learning
Part of Phase 8: Adaptive Immune System
"""

import time
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from collections import deque
import random

logger = logging.getLogger("AETHER-X.AdaptiveImmune")


@dataclass
class MLModel:
    """ML model information"""
    name: str
    type: str  # classifier, detector, predictor
    accuracy: float
    version: str
    trained_at: datetime
    features: List[str]


@dataclass
class ThreatPattern:
    """Known threat pattern"""
    id: str
    pattern: str
    category: str
    severity: str
    first_seen: datetime
    occurrences: int
    mitigation: str


class AdaptiveImmune:
    """
    Adaptive Immune System - AI Self-Training
    Part of Phase 8: Adaptive Immune System
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # ML Models
        self.models: Dict[str, MLModel] = {}
        self.active_model: str = "anomaly_detector"
        
        # Threat patterns
        self.threat_patterns: Dict[str, ThreatPattern] = {}
        
        # Training data
        self.training_data: deque = deque(maxlen=10000)
        
        # Learning stats
        self.stats = {
            "total_predictions": 0,
            "correct_predictions": 0,
            "models_trained": 0,
            "patterns_learned": 0,
            "false_positives": 0,
            "false_negatives": 0
        }
        
        # Initialize base models
        self._initialize_models()
        
        logger.info("🧬 Adaptive Immune System initialized")
    
    def _initialize_models(self):
        """Initialize base ML models"""
        self.models = {
            "anomaly_detector": MLModel(
                name="anomaly_detector",
                type="detector",
                accuracy=0.85,
                version="1.0.0",
                trained_at=datetime.now(),
                features=["cpu", "memory", "network", "process", "disk"]
            ),
            "threat_classifier": MLModel(
                name="threat_classifier",
                type="classifier",
                accuracy=0.88,
                version="1.0.0",
                trained_at=datetime.now(),
                features=["signature", "behavior", "context"]
            ),
            "behavior_predictor": MLModel(
                name="behavior_predictor",
                type="predictor",
                accuracy=0.82,
                version="1.0.0",
                trained_at=datetime.now(),
                features=["historical", "temporal", "spatial"]
            )
        }
    
    async def start(self):
        """Start the adaptive immune system"""
        self.is_running = True
        
        # Start learning loop
        asyncio.create_task(self._learning_loop())
        
        logger.info("✅ Adaptive Immune System started")
    
    async def stop(self):
        """Stop the adaptive immune system"""
        self.is_running = False
        logger.info("✅ Adaptive Immune System stopped")
    
    async def _learning_loop(self):
        """Continuous learning loop"""
        while self.is_running:
            try:
                # Process pending training data
                await self._process_training_data()
                
                # Retrain models periodically
                await self._periodic_retrain()
                
                # Update threat patterns
                await self._update_threat_patterns()
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in learning loop: {e}")
                await asyncio.sleep(10)
    
    async def _process_training_data(self):
        """Process accumulated training data"""
        if len(self.training_data) < 10:
            return
        
        # In production, would actually train the model
        # For demo, simulate learning
        
        batch_size = min(32, len(self.training_data))
        batch = list(self.training_data)[-batch_size:]
        
        # Simulate training accuracy improvement
        for model in self.models.values():
            improvement = random.uniform(0.001, 0.005)
            model.accuracy = min(0.99, model.accuracy + improvement)
        
        self.stats["models_trained"] += 1
        
        logger.info(f"🧠 Processed {batch_size} training samples")
    
    async def _periodic_retrain(self):
        """Retrain models periodically"""
        # In production, would retrain on schedule
        pass
    
    async def _update_threat_patterns(self):
        """Update threat pattern database"""
        # In production, would analyze recent threats
        pass
    
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data for anomalies"""
        self.stats["total_predictions"] += 1
        
        # Use anomaly detector
        model = self.models.get(self.active_model)
        if not model:
            return {"anomaly": False, "score": 0, "confidence": 0}
        
        # Simulate anomaly detection
        features = data.get("features", {})
        
        # Calculate anomaly score based on features
        score = 0.0
        
        # Check for suspicious patterns
        if features.get("cpu", 0) > 90:
            score += 30
        if features.get("memory", 0) > 85:
            score += 25
        if features.get("network_anomaly", False):
            score += 35
        if features.get("process_suspicious", False):
            score += 40
        
        # Add some randomness for realism
        score += random.uniform(-5, 5)
        score = max(0, min(100, score))
        
        result = {
            "anomaly": score > 30,
            "score": score,
            "confidence": model.accuracy,
            "model": model.name,
            "recommendations": self._get_recommendations(score)
        }
        
        # Track prediction
        if score > 30:
            # Would verify with actual labels in production
            pass
        
        return result
    
    def _get_recommendations(self, score: float) -> List[str]:
        """Get recommendations based on score"""
        if score > 70:
            return [
                "Immediate investigation recommended",
                "Consider isolating affected system",
                "Alert security team"
            ]
        elif score > 50:
            return [
                "Monitor closely",
                "Gather more evidence",
                "Prepare response plan"
            ]
        elif score > 30:
            return [
                "Log for review",
                "Continue monitoring"
            ]
        else:
            return ["Normal operation"]
    
    async def classify_threat(self, threat_data: Dict[str, Any]) -> Dict[str, Any]:
        """Classify a threat"""
        model = self.models.get("threat_classifier")
        
        # Extract features
        signature = threat_data.get("signature", "")
        behavior = threat_data.get("behavior", [])
        context = threat_data.get("context", {})
        
        # Simple classification (in production, would use actual model)
        categories = ["malware", "intrusion", "exfiltration", "privilege_escalation", "dos"]
        
        # Simulate classification
        category = random.choice(categories)
        severity = random.choice(["low", "medium", "high", "critical"])
        
        return {
            "category": category,
            "severity": severity,
            "confidence": model.accuracy if model else 0.8,
            "model": "threat_classifier"
        }
    
    async def predict(self, historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Predict future threats"""
        model = self.models.get("behavior_predictor")
        
        # Simple prediction (in production, would use actual model)
        predictions = {
            "next_24h": {
                "expected_threats": random.randint(5, 20),
                "risk_level": random.choice(["low", "medium", "high"]),
                "top_categories": random.sample(["malware", "intrusion", "phishing"], 2)
            },
            "next_7d": {
                "expected_threats": random.randint(30, 100),
                "risk_level": random.choice(["low", "medium", "high"]),
                "recommended_actions": [
                    "Increase monitoring",
                    "Patch vulnerable systems",
                    "Review access controls"
                ]
            }
        }
        
        return predictions
    
    def add_training_data(self, features: Dict[str, Any], label: int):
        """Add training data"""
        self.training_data.append({
            "features": features,
            "label": label,
            "timestamp": datetime.now()
        })
    
    def get_model_status(self) -> List[Dict[str, Any]]:
        """Get status of all models"""
        return [
            {
                "name": m.name,
                "type": m.type,
                "accuracy": m.accuracy,
                "version": m.version,
                "trained_at": m.trained_at.isoformat(),
                "features": m.features
            }
            for m in self.models.values()
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get adaptive immune statistics"""
        accuracy = 0
        if self.stats["total_predictions"] > 0:
            accuracy = self.stats["correct_predictions"] / self.stats["total_predictions"]
        
        return {
            "total_predictions": self.stats["total_predictions"],
            "accuracy": accuracy,
            "models_trained": self.stats["models_trained"],
            "patterns_learned": len(self.threat_patterns),
            "training_samples": len(self.training_data),
            "false_positives": self.stats["false_positives"],
            "false_negatives": self.stats["false_negatives"]
        }
