"""
AETHER-X Ethics Engine
Self-Sovereign AI Governance
Part of Phase 18: Self-Sovereign AI
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import random
import hashlib

logger = logging.getLogger("AETHER-X.Ethics")


@dataclass
class GovernancePolicy:
    """Governance policy"""
    id: str
    name: str
    description: str
    severity_threshold: str  # low, medium, high, critical
    human_approval_required: bool
    jurisdictions: List[str]


@dataclass
class DecisionLog:
    """Decision log entry"""
    id: str
    timestamp: datetime
    agent: str
    action: str
    risk_level: str
    approved: bool
    human_approved: bool
    hash: str


class EthicsEngine:
    """
    Ethics Engine - AI Governance
    Part of Phase 18: Self-Sovereign AI
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # Policies
        self.policies: Dict[str, GovernancePolicy] = {}
        
        # Decision logs (blockchain-like)
        self.decision_logs: List[DecisionLog] = []
        
        # Human approval requests
        pending_approvals: Dict[str, Dict[str, Any]] = {}
        
        # Dead man's switch
        self.last_human_contact = datetime.now()
        self.dead_man_triggered = False
        
        # Statistics
        self.stats = {
            "total_decisions": 0,
            "approved_decisions": 0,
            "rejected_decisions": 0,
            "human_overrides": 0,
            "policies_violated": 0
        }
        
        # Initialize policies
        self._initialize_policies()
        
        logger.info("⚖️ Ethics Engine initialized")
    
    def _initialize_policies(self):
        """Initialize governance policies"""
        self.policies = {
            "civilian_infrastructure": GovernancePolicy(
                id="POL-001",
                name="Civilian Infrastructure Protection",
                description="Never attack civilian infrastructure",
                severity_threshold="critical",
                human_approval_required=True,
                jurisdictions=["all"]
            ),
            "offensive_actions": GovernancePolicy(
                id="POL-002",
                name="Offensive Action Approval",
                description="All offensive actions require approval above threshold",
                severity_threshold="high",
                human_approval_required=True,
                jurisdictions=["all"]
            ),
            "data_privacy": GovernancePolicy(
                id="POL-003",
                name="Data Privacy",
                description="Respect data privacy regulations",
                severity_threshold="medium",
                human_approval_required=False,
                jurisdictions=["EU", "US", "UK"]
            ),
            "escalation_limits": GovernancePolicy(
                id="POL-004",
                name="Escalation Limits",
                description="Limit attack escalation levels",
                severity_threshold="high",
                human_approval_required=True,
                jurisdictions=["all"]
            ),
            "international_law": GovernancePolicy(
                id="POL-005",
                name="International Law Compliance",
                description="Comply with international cyber law",
                severity_threshold="critical",
                human_approval_required=True,
                jurisdictions=["all"]
            )
        }
    
    async def start(self):
        """Start the ethics engine"""
        self.is_running = True
        
        # Start governance loop
        asyncio.create_task(self._governance_loop())
        
        # Start dead man's switch monitor
        asyncio.create_task(self._dead_man_monitor())
        
        logger.info("✅ Ethics Engine started")
    
    async def stop(self):
        """Stop the ethics engine"""
        self.is_running = False
        logger.info("✅ Ethics Engine stopped")
    
    async def _governance_loop(self):
        """Governance monitoring loop"""
        while self.is_running:
            try:
                # Check pending approvals
                await self._check_pending_approvals()
                
                # Log decisions
                await self._log_decisions()
                
                await asyncio.sleep(10)
                
            except Exception as e:
                logger.error(f"Error in governance loop: {e}")
                await asyncio.sleep(30)
    
    async def _dead_man_monitor(self):
        """Monitor dead man's switch"""
        while self.is_running:
            try:
                timeout = self.config.phase18.switch_timeout
                if (datetime.now() - self.last_human_contact).total_seconds() > timeout:
                    if not self.dead_man_triggered:
                        await self._trigger_dead_man_switch()
                
                await asyncio.sleep(60)
                
            except Exception as e:
                logger.error(f"Error in dead man monitor: {e}")
                await asyncio.sleep(30)
    
    async def _trigger_dead_man_switch(self):
        """Trigger dead man's switch"""
        logger.critical("⚠️ DEAD MAN'S SWITCH TRIGGERED - No human contact!")
        self.dead_man_triggered = True
        
        # Disable all offensive actions
        # In production, would send alerts and disable offensive capabilities
    
    async def _check_pending_approvals(self):
        """Check pending human approvals"""
        # In production, would check for pending approval requests
        pass
    
    async def _log_decisions(self):
        """Log decisions to immutable ledger"""
        # In production, would write to blockchain
        pass
    
    def record_human_contact(self):
        """Record human contact (dead man's switch reset)"""
        self.last_human_contact = datetime.now()
        if self.dead_man_triggered:
            logger.info("✅ Dead man's switch reset by human")
            self.dead_man_triggered = False
    
    async def evaluate_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate if an action is allowed"""
        self.stats["total_decisions"] += 1
        
        action_type = action.get("type", "unknown")
        severity = action.get("severity", "low")
        target = action.get("target", {})
        agent = action.get("agent", "unknown")
        
        # Check policies
        violations = []
        
        for policy in self.policies.values():
            if self._check_policy_violation(action, policy):
                violations.append(policy.name)
        
        # Check severity threshold
        severity_levels = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        action_severity = severity_levels.get(severity, 1)
        policy_severity = severity_levels.get(policy.severity_threshold, 1)
        
        # Decision
        requires_approval = (
            action_severity >= policy_severity or
            len(violations) > 0 or
            self.dead_man_triggered and action_type in ["offensive", "counter_attack"]
        )
        
        result = {
            "approved": not requires_approval,
            "requires_human_approval": requires_approval,
            "violations": violations,
            "reason": ""
        }
        
        if requires_approval:
            result["reason"] = f"Severity: {severity}, Violations: {violations or 'none'}"
            self.stats["pending_approvals"] += 1
        else:
            self.stats["approved_decisions"] += 1
        
        # Log decision
        self._log_decision(agent, action_type, severity, result["approved"], False)
        
        return result
    
    def _check_policy_violation(self, action: Dict[str, Any], policy: GovernancePolicy) -> bool:
        """Check if action violates policy"""
        if policy.id == "POL-001":
            # Civilian infrastructure
            target_type = action.get("target", {}).get("type", "")
            if target_type in ["hospital", "power_grid", "water_system", "civilian"]:
                return True
        
        elif policy.id == "POL-002":
            # Offensive actions
            if action.get("type") in ["offensive", "counter_attack", "attack"]:
                if action.get("severity") in ["high", "critical"]:
                    return True
        
        return False
    
    def _log_decision(self, agent: str, action: str, risk: str, approved: bool, human_approved: bool):
        """Log decision to immutable ledger"""
        # Create hash for immutability
        data = f"{agent}:{action}:{risk}:{approved}:{datetime.now().isoformat()}"
        hash_value = hashlib.sha256(data.encode()).hexdigest()[:16]
        
        log = DecisionLog(
            id=f"LOG-{len(self.decision_logs)+1}",
            timestamp=datetime.now(),
            agent=agent,
            action=action,
            risk_level=risk,
            approved=approved,
            human_approved=human_approved,
            hash=hash_value
        )
        
        self.decision_logs.append(log)
        
        # Update stats
        if approved:
            self.stats["approved_decisions"] += 1
        else:
            self.stats["rejected_decisions"] += 1
        
        if human_approved:
            self.stats["human_overrides"] += 1
    
    async def request_human_approval(self, action: Dict[str, Any]) -> str:
        """Request human approval for action"""
        request_id = f"APR-{len(self.pending_approvals)+1}"
        
        self.pending_approvals[request_id] = {
            "id": request_id,
            "timestamp": datetime.now(),
            "action": action,
            "status": "pending"
        }
        
        logger.info(f"📋 Human approval requested: {request_id}")
        
        return request_id
    
    async def approve_action(self, request_id: str, approved: bool) -> bool:
        """Approve or reject action"""
        if request_id not in self.pending_approvals:
            return False
        
        request = self.pending_approvals[request_id]
        request["status"] = "approved" if approved else "rejected"
        request["response_time"] = datetime.now()
        
        if not approved:
            self.stats["rejected_decisions"] += 1
            self.stats["human_overrides"] += 1
        
        return True
    
    def get_pending_approvals(self) -> List[Dict[str, Any]]:
        """Get pending approval requests"""
        return [
            {
                "id": req["id"],
                "timestamp": req["timestamp"].isoformat(),
                "action": req["action"],
                "status": req["status"]
            }
            for req in self.pending_approvals.values()
            if req["status"] == "pending"
        ]
    
    def get_decision_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get decision logs"""
        logs = self.decision_logs[-limit:]
        return [
            {
                "id": log.id,
                "timestamp": log.timestamp.isoformat(),
                "agent": log.agent,
                "action": log.action,
                "risk_level": log.risk_level,
                "approved": log.approved,
                "human_approved": log.human_approved,
                "hash": log.hash
            }
            for log in logs
        ]
    
    def get_policies(self) -> List[Dict[str, Any]]:
        """Get all policies"""
        return [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "severity_threshold": p.severity_threshold,
                "human_approval_required": p.human_approval_required,
                "jurisdictions": p.jurisdictions
            }
            for p in self.policies.values()
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get ethics engine statistics"""
        return {
            "total_decisions": self.stats["total_decisions"],
            "approved_decisions": self.stats["approved_decisions"],
            "rejected_decisions": self.stats["rejected_decisions"],
            "human_overrides": self.stats["human_overrides"],
            "policies": len(self.policies),
            "pending_approvals": len(self.get_pending_approvals()),
            "dead_man_active": self.dead_man_triggered,
            "last_human_contact": self.last_human_contact.isoformat()
        }
