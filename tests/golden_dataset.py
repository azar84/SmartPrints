"""
Golden Dataset for SmartPrints Agent Testing.

This module provides comprehensive test data for all agent types (A1-A12).
Use this dataset for consistent testing, validation, and benchmarking.

Usage:
1. Import specific test data for your agent
2. Use residential/commercial scenarios for standard testing
3. Use edge cases for boundary condition testing
4. Use error scenarios for error handling validation
"""

from uuid import uuid4
from datetime import datetime
from typing import Dict, List, Any


class GoldenDataset:
    """Comprehensive test dataset for SmartPrints agents."""
    
    # Base project data
    BASE_PROJECT_DATA = {
        "project_id": str(uuid4()),
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "status": "active"
    }
    
    # Address data
    ADDRESSES = {
        "residential": {
            "single_family": "123 Oak Street, Springfield, IL 62701",
            "townhouse": "456 Maple Avenue, Springfield, IL 62702", 
            "condo": "789 Pine Drive, Springfield, IL 62703"
        },
        "commercial": {
            "office": "100 Business Plaza, Springfield, IL 62704",
            "retail": "200 Shopping Center, Springfield, IL 62705",
            "industrial": "300 Industrial Park, Springfield, IL 62706"
        },
        "mixed_use": {
            "residential_commercial": "400 Main Street, Springfield, IL 62707",
            "live_work": "500 Creative District, Springfield, IL 62708"
        }
    }
    
    # Lot data scenarios
    LOT_SCENARIOS = {
        "small_residential": {
            "lot_area": 5000.0,  # 5000 sq ft
            "lot_frontage": 50.0,  # 50 ft
            "lot_depth": 100.0,  # 100 ft
            "lot_shape": "rectangular",
            "topography": "flat",
            "soil_type": "clay"
        },
        "medium_residential": {
            "lot_area": 12000.0,  # 12000 sq ft
            "lot_frontage": 80.0,  # 80 ft
            "lot_depth": 150.0,  # 150 ft
            "lot_shape": "rectangular",
            "topography": "slight_slope",
            "soil_type": "sandy_loam"
        },
        "large_residential": {
            "lot_area": 25000.0,  # 25000 sq ft
            "lot_frontage": 150.0,  # 150 ft
            "lot_depth": 166.67,  # 166.67 ft
            "lot_shape": "rectangular",
            "topography": "rolling",
            "soil_type": "loam"
        },
        "small_commercial": {
            "lot_area": 15000.0,  # 15000 sq ft
            "lot_frontage": 100.0,  # 100 ft
            "lot_depth": 150.0,  # 150 ft
            "lot_shape": "rectangular",
            "topography": "flat",
            "soil_type": "clay"
        },
        "large_commercial": {
            "lot_area": 100000.0,  # 100000 sq ft
            "lot_frontage": 300.0,  # 300 ft
            "lot_depth": 333.33,  # 333.33 ft
            "lot_shape": "rectangular",
            "topography": "flat",
            "soil_type": "sandy"
        },
        "irregular_shape": {
            "lot_area": 8000.0,  # 8000 sq ft
            "lot_frontage": 60.0,  # 60 ft
            "lot_depth": 133.33,  # 133.33 ft
            "lot_shape": "irregular",
            "topography": "sloped",
            "soil_type": "rocky"
        }
    }
    
    # Zoning scenarios (for A1-Zoning agent)
    ZONING_SCENARIOS = {
        "residential_single_family": {
            "zoning_classification": "R-1",
            "max_coverage": 0.35,
            "max_far": 0.5,
            "max_height": 35.0,
            "setback_requirements": {
                "front": 25.0,
                "rear": 20.0,
                "side": 10.0
            },
            "parking_requirements": {
                "residential": 2.0,  # 2 spaces per unit
                "visitor": 0.5  # 0.5 spaces per unit
            }
        },
        "residential_multi_family": {
            "zoning_classification": "R-3",
            "max_coverage": 0.45,
            "max_far": 0.8,
            "max_height": 45.0,
            "setback_requirements": {
                "front": 20.0,
                "rear": 15.0,
                "side": 8.0
            },
            "parking_requirements": {
                "residential": 1.5,  # 1.5 spaces per unit
                "visitor": 0.3  # 0.3 spaces per unit
            }
        },
        "commercial_office": {
            "zoning_classification": "C-1",
            "max_coverage": 0.6,
            "max_far": 1.2,
            "max_height": 60.0,
            "setback_requirements": {
                "front": 15.0,
                "rear": 10.0,
                "side": 5.0
            },
            "parking_requirements": {
                "office": 3.0,  # 3 spaces per 1000 sq ft
                "visitor": 1.0  # 1 space per 1000 sq ft
            }
        },
        "commercial_retail": {
            "zoning_classification": "C-2",
            "max_coverage": 0.7,
            "max_far": 1.5,
            "max_height": 50.0,
            "setback_requirements": {
                "front": 10.0,
                "rear": 10.0,
                "side": 5.0
            },
            "parking_requirements": {
                "retail": 4.0,  # 4 spaces per 1000 sq ft
                "visitor": 2.0  # 2 spaces per 1000 sq ft
            }
        }
    }
    
    # Site layout scenarios (for A2-SiteLayout agent)
    SITE_LAYOUT_SCENARIOS = {
        "single_family_residential": {
            "building_type": "single_family",
            "building_area": 2500.0,  # 2500 sq ft
            "building_height": 30.0,  # 30 ft
            "parking_spaces": 4,
            "landscaping_area": 0.3,  # 30% of lot
            "utilities": {
                "water": "municipal",
                "sewer": "municipal",
                "electric": "overhead",
                "gas": "underground"
            }
        },
        "multi_family_residential": {
            "building_type": "multi_family",
            "building_area": 8000.0,  # 8000 sq ft
            "building_height": 40.0,  # 40 ft
            "units": 8,
            "parking_spaces": 16,
            "landscaping_area": 0.25,  # 25% of lot
            "utilities": {
                "water": "municipal",
                "sewer": "municipal",
                "electric": "underground",
                "gas": "underground"
            }
        },
        "office_building": {
            "building_type": "office",
            "building_area": 15000.0,  # 15000 sq ft
            "building_height": 55.0,  # 55 ft
            "floors": 3,
            "parking_spaces": 60,
            "landscaping_area": 0.2,  # 20% of lot
            "utilities": {
                "water": "municipal",
                "sewer": "municipal",
                "electric": "underground",
                "gas": "underground"
            }
        }
    }
    
    # Floor plan scenarios (for A3-FloorPlans agent)
    FLOOR_PLAN_SCENARIOS = {
        "single_family_ranch": {
            "style": "ranch",
            "bedrooms": 3,
            "bathrooms": 2,
            "living_area": 1800.0,
            "garage_area": 400.0,
            "total_area": 2200.0,
            "rooms": {
                "living_room": 300.0,
                "kitchen": 200.0,
                "dining_room": 150.0,
                "master_bedroom": 250.0,
                "bedroom_2": 150.0,
                "bedroom_3": 120.0,
                "master_bath": 100.0,
                "bathroom_2": 80.0,
                "garage": 400.0
            }
        },
        "single_family_two_story": {
            "style": "two_story",
            "bedrooms": 4,
            "bathrooms": 3,
            "living_area": 2800.0,
            "garage_area": 500.0,
            "total_area": 3300.0,
            "rooms": {
                "living_room": 400.0,
                "kitchen": 250.0,
                "dining_room": 200.0,
                "family_room": 300.0,
                "master_bedroom": 300.0,
                "bedroom_2": 150.0,
                "bedroom_3": 150.0,
                "bedroom_4": 120.0,
                "master_bath": 120.0,
                "bathroom_2": 80.0,
                "bathroom_3": 60.0,
                "garage": 500.0
            }
        },
        "office_open_plan": {
            "style": "open_office",
            "workstations": 20,
            "conference_rooms": 3,
            "total_area": 5000.0,
            "rooms": {
                "reception": 200.0,
                "open_office": 3000.0,
                "conference_room_1": 300.0,
                "conference_room_2": 200.0,
                "conference_room_3": 150.0,
                "break_room": 250.0,
                "storage": 100.0,
                "restrooms": 200.0,
                "mechanical": 200.0
            }
        }
    }
    
    # Edge cases and error scenarios
    EDGE_CASES = {
        "minimal_lot": {
            "lot_area": 1000.0,  # Very small lot
            "lot_frontage": 20.0,
            "lot_depth": 50.0,
            "constraints": "maximum"
        },
        "maximal_lot": {
            "lot_area": 1000000.0,  # Very large lot
            "lot_frontage": 1000.0,
            "lot_depth": 1000.0,
            "constraints": "minimum"
        },
        "irregular_boundaries": {
            "lot_area": 7500.0,
            "lot_shape": "irregular",
            "boundaries": [
                {"x": 0, "y": 0},
                {"x": 100, "y": 0},
                {"x": 120, "y": 50},
                {"x": 80, "y": 100},
                {"x": 0, "y": 75}
            ]
        },
        "steep_slope": {
            "lot_area": 10000.0,
            "topography": "steep_slope",
            "slope_percentage": 25.0,
            "constraints": "grading_required"
        }
    }
    
    # Error scenarios for testing error handling
    ERROR_SCENARIOS = {
        "invalid_lot_area": {
            "lot_area": -1000.0,  # Negative area
            "expected_error": "ValueError"
        },
        "missing_required_field": {
            "lot_area": 5000.0,
            "lot_frontage": None,  # Missing required field
            "expected_error": "ValidationError"
        },
        "invalid_coordinates": {
            "lot_boundaries": [
                {"x": "invalid", "y": 0},  # Invalid coordinate type
                {"x": 100, "y": 0}
            ],
            "expected_error": "TypeError"
        },
        "excessive_coverage": {
            "lot_area": 5000.0,
            "building_area": 4000.0,  # 80% coverage (exceeds typical limits)
            "expected_error": "ValidationError"
        }
    }
    
    # Performance test scenarios
    PERFORMANCE_SCENARIOS = {
        "light_load": {
            "requests_per_minute": 10,
            "concurrent_users": 5,
            "expected_response_time": 1.0
        },
        "medium_load": {
            "requests_per_minute": 50,
            "concurrent_users": 25,
            "expected_response_time": 1.5
        },
        "heavy_load": {
            "requests_per_minute": 100,
            "concurrent_users": 50,
            "expected_response_time": 2.0
        },
        "stress_test": {
            "requests_per_minute": 200,
            "concurrent_users": 100,
            "expected_response_time": 3.0
        }
    }
    
    @classmethod
    def get_residential_scenario(cls, scenario_type: str = "medium_residential") -> Dict[str, Any]:
        """Get residential test scenario."""
        return {
            **cls.BASE_PROJECT_DATA,
            "address": cls.ADDRESSES["residential"]["single_family"],
            "lot_data": cls.LOT_SCENARIOS[scenario_type],
            "zoning_data": cls.ZONING_SCENARIOS["residential_single_family"],
            "site_layout": cls.SITE_LAYOUT_SCENARIOS["single_family_residential"],
            "floor_plan": cls.FLOOR_PLAN_SCENARIOS["single_family_ranch"]
        }
    
    @classmethod
    def get_commercial_scenario(cls, scenario_type: str = "office") -> Dict[str, Any]:
        """Get commercial test scenario."""
        return {
            **cls.BASE_PROJECT_DATA,
            "address": cls.ADDRESSES["commercial"]["office"],
            "lot_data": cls.LOT_SCENARIOS["large_commercial"],
            "zoning_data": cls.ZONING_SCENARIOS["commercial_office"],
            "site_layout": cls.SITE_LAYOUT_SCENARIOS["office_building"],
            "floor_plan": cls.FLOOR_PLAN_SCENARIOS["office_open_plan"]
        }
    
    @classmethod
    def get_edge_case_scenario(cls, case_type: str) -> Dict[str, Any]:
        """Get edge case test scenario."""
        return {
            **cls.BASE_PROJECT_DATA,
            "address": cls.ADDRESSES["residential"]["single_family"],
            "lot_data": cls.LOT_SCENARIOS["small_residential"],
            "zoning_data": cls.ZONING_SCENARIOS["residential_single_family"],
            "edge_case": cls.EDGE_CASES[case_type]
        }
    
    @classmethod
    def get_error_scenario(cls, error_type: str) -> Dict[str, Any]:
        """Get error test scenario."""
        return {
            **cls.BASE_PROJECT_DATA,
            "address": cls.ADDRESSES["residential"]["single_family"],
            "error_data": cls.ERROR_SCENARIOS[error_type]
        }
    
    @classmethod
    def get_performance_scenario(cls, load_type: str) -> Dict[str, Any]:
        """Get performance test scenario."""
        return {
            **cls.BASE_PROJECT_DATA,
            "performance_data": cls.PERFORMANCE_SCENARIOS[load_type]
        }


# Convenience functions for common test scenarios
def get_small_residential_test_data():
    """Get small residential test data."""
    return GoldenDataset.get_residential_scenario("small_residential")

def get_medium_residential_test_data():
    """Get medium residential test data."""
    return GoldenDataset.get_residential_scenario("medium_residential")

def get_large_residential_test_data():
    """Get large residential test data."""
    return GoldenDataset.get_residential_scenario("large_residential")

def get_office_commercial_test_data():
    """Get office commercial test data."""
    return GoldenDataset.get_commercial_scenario("office")

def get_retail_commercial_test_data():
    """Get retail commercial test data."""
    return GoldenDataset.get_commercial_scenario("retail")

def get_minimal_lot_edge_case():
    """Get minimal lot edge case."""
    return GoldenDataset.get_edge_case_scenario("minimal_lot")

def get_irregular_boundaries_edge_case():
    """Get irregular boundaries edge case."""
    return GoldenDataset.get_edge_case_scenario("irregular_boundaries")

def get_invalid_lot_area_error():
    """Get invalid lot area error scenario."""
    return GoldenDataset.get_error_scenario("invalid_lot_area")

def get_missing_field_error():
    """Get missing field error scenario."""
    return GoldenDataset.get_error_scenario("missing_required_field")

def get_light_load_performance():
    """Get light load performance scenario."""
    return GoldenDataset.get_performance_scenario("light_load")

def get_heavy_load_performance():
    """Get heavy load performance scenario."""
    return GoldenDataset.get_performance_scenario("heavy_load")


# Validation helpers
def validate_test_data(data: Dict[str, Any], required_fields: List[str]) -> bool:
    """Validate test data has required fields."""
    for field in required_fields:
        if field not in data:
            return False
    return True

def validate_lot_data(lot_data: Dict[str, Any]) -> bool:
    """Validate lot data structure."""
    required_fields = ["lot_area", "lot_frontage", "lot_depth"]
    return validate_test_data(lot_data, required_fields)

def validate_zoning_data(zoning_data: Dict[str, Any]) -> bool:
    """Validate zoning data structure."""
    required_fields = ["zoning_classification", "max_coverage", "max_far"]
    return validate_test_data(zoning_data, required_fields)

def validate_performance_metrics(response_time: float, memory_usage: float) -> bool:
    """Validate performance metrics."""
    return response_time < 2.0 and memory_usage < 50.0
