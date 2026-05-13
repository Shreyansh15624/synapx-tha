from core.schemas import ClaimRoutingOutput

def route_claim(claim: ClaimRoutingOutput) -> ClaimRoutingOutput:
    """
    Applies the deterministic business rules to route the extracted claim data.
    Overrides any routing guesses made by the LLM during the extraction phase.
    """
    extracted = claim.extractedFields
    missing_fields = []

    # 1. Checking for the Missing Mandatory Fields
    # We define what we consider 'mandatory' based on the Synapx brief requirements
    mandatory_checks = {
        "Policy Number": extracted.policy_information.policy_number,
        "Policyholder Name": extracted.policy_information.policyholder_name,
        "Incident Date": extracted.incident_information.date,
        "Incident Location": extracted.incident_information.location,
        "Claimant Name": extracted.involved_parties.claimant,
        "Asset Type": extracted.asset_details.asset_type,
    }

    for field_name, value in mandatory_checks.items():
        if not value:
            missing_fields.append(field_name)
    
    claim.missingFields = missing_fields

    # Rule-1: Missing Fields -> Manual Review
    if missing_fields:
        claim.recommendedRoute = "Manual review"
        claim.reasoning = f"Missing mandatory fields: {", ".join(missing_fields)}"
        return claim
    
    # Rule-2: Fraud Keywords -> Investigation Flag
    desc = extracted.incident_information.description.lower() if extracted.incident_information.description else ""
    fraud_keywords = {"fraud", "inconsistent", "staged"}
    if any(keyword in desc for keyword in fraud_keywords):
        claim.recommendedRoute = "Investigation Flag"
        claim.reasoning = "Description contains flagged keywords indicating potential fraud."
        return claim
    
    # Rule-3: Injury Claim -> Specialist Queue
    claim_type = extracted.claim_type.lower() if extracted.claim_type else ""
    if "injury" in claim_type:
        claim.recommendedRoute = "Specialist Queue"
        claim.reasoning = "Claim type involves personal injury."
        return claim
    
    # Rule-4: Low Damage -> Fast-track
    damage = extracted.asset_details.estimated_damage
    if damage is not None and damage < 25000:
        claim.recommendedRoute = "Fast-track"
        claim.reasoning = f"Estimated Damage (${damage}) is below the $25000 threshold."
        return claim
    
    # Rule-5: Fallback if none of the above rules apply
    claim.recommendedRoute = "Standard Queue"
    claim.reasoning = "All fields are present, but doesn't meet the Fast-track or Specialist criteria."
    return claim