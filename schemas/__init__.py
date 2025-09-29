"""
SmartPrints Data Contracts

This module contains all Pydantic schemas that define the data contracts
between agents in the SmartPrints multi-agent architecture.

All schemas are versioned and validated to ensure type safety and
backward compatibility across the system.
"""

from .base import BaseSchema, VersionedSchema, ArtifactSchema
from .site import SiteConstraints, SitePlan, BuildableEnvelope
from .planning import PlanSolution, Room, Corridor, Stair, Floor

# TODO: Add remaining schema modules as they are implemented
# from .openings import OpeningsPackage, Door, Window, OpeningType
# from .kitchen import KitchenPackage, CabinetRun, Appliance, WorkZone
# from .structure import StructureOverlay, BearingLine, JoistDirection, Lintel
# from .elevations import Elevations, Sections, FacadeComposition
# from .qa import QAReport, Violation, Severity, RuleReference
# from .sheets import SheetSet, CADLayer, ScheduleData
# from .workflow import WorkflowState, AgentResult, HITLCheckpoint

__all__ = [
    # Base schemas
    "BaseSchema",
    "VersionedSchema", 
    "ArtifactSchema",
    
    # Site schemas
    "SiteConstraints",
    "SitePlan",
    "BuildableEnvelope",
    
    # Planning schemas
    "PlanSolution",
    "Room",
    "Corridor", 
    "Stair",
    "Floor",
    
    # TODO: Add remaining schemas as modules are implemented
]
