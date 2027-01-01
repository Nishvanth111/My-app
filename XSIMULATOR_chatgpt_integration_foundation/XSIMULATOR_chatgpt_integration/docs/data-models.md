# Data model baseline

Pydantic models in `shared/models.py` are proposed interchange contracts. They are not a
replacement for Gemini's persistence entities. Map database entities to these DTOs at the
backend boundary after inspecting the actual schema.

Key entities: Project, Subsystem, Parameter, FileReference, ModelGenerationRequest,
EngineeringResult, TelemetryPoint and ApiError.

Every extracted or generated engineering value should retain provenance, unit, classification
and confidence where applicable. Unknown provenance must remain explicitly unknown.
