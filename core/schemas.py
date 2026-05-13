from pydantic import BaseModel, Field
from typing import Optional, List

# ----- Sub-Models for the Extracted Fields -----

class PolicyInformation(BaseModel):
    policy_number: Optional[str] = Field(None, description="The alphanumeric policy number.")
    policyholder_name: Optional[str] = Field(None, description="Full name of the insured policy holder.")
    effective_dates: Optional[str] = Field(None, description="Start and end dates of the policy coverage.")

class IncidentInformation(BaseModel):
    date: Optional[str] = Field(None, description="Date of the incident.")
    time: Optional[str] = Field(None, description="Time of the incident.")
    location: Optional[str] = Field(None, description="Street, City, State or description of where the loss has occurred.")
    description: Optional[str] = Field(None, description="Detailed narrative of the accident or loss occurred.")

class InvolvedParties(BaseModel):
    claimant: Optional[str] = Field(None, description="Name of the person filing the claim.")
    third_parties: Optional[List[str]] = Field(default_factory=list, description="Names of any other drivers, passengers or witness involved.")
    contact_details: Optional[str] = Field(None, description="Phone numbers or emails of the involved parties.")

class AssetDetails(BaseModel):
    asset_type: Optional[str] = Field(None, description="Type of asset damaged (e.g., Vehicle, Property).")
    asset_id: Optional[str] = Field(None, description="VIN (Vehicle Identification Number) or plate number.")
    estimated_damage: Optional[float] = Field(None, description="Estimated monetary amount of the damage. Extract just the number.")

class ExtractedFields(BaseModel):
    policy_information: PolicyInformation
    incident_information: IncidentInformation
    involved_parties: InvolvedParties
    asset_details:AssetDetails
    claim_type: Optional[str] = Field(None, description="The nature of the claim (e.g, Collision, Injury, Theft).")
    attachments: Optional[List[str]] = Field(default_factory=list, description="List of mentioned attachments or documents like Police Reports.")
    initial_estimate: Optional[float] = Field(None, description="Initial repair estimate amount, if explicitly stated.")

# ----- Final Output Schema -----

class ClaimRoutingOutput(BaseModel):
    """
    The final JSON structure mandated by the Synapx assessment brief.
    """
    extractedFields: ExtractedFields
    missingFields: List[str] = Field(default_factory=list, description="List of mandatory fields that were null or missing.")
    recommendedRoute: str = Field(..., description="The queue this claim should be sent to (e.g., Fast-track, Manual review, Specialist Queue, Investigation Flag).")
    reasoning: str = Field(..., description="A short concise explanation justifying the decision based on the rules.")