from pydantic import BaseModel, Field

class AddressInput(BaseModel):
    name: str = Field(..., description="User-friendly name of the delivery customer location")
    address: str = Field(..., description="Physical street address query description")
    demand: float = Field(0.0, description="Payload weight constraint metrics in KG")
    window_start: float = Field(0.0, description="Opening deadline window past midnight in minutes")
    window_end: float = Field(1440.0, description="Closing deadline window past midnight in minutes")
    fallback_lon: float = Field(..., description="Safety longitude fallback parameter")
    fallback_lat: float = Field(..., description="Safety latitude fallback parameter")
    delivery_status: str = Field("Success", description="Status code indicator: Success, Skipped, Pending")

class VehicleInput(BaseModel):
    vehicle_id: int
    max_capacity: float

class FleetOptimizationRequest(BaseModel):
    vehicles: list[VehicleInput]
    locations: list[AddressInput]
