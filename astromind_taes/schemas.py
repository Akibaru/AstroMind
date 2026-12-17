"""Strict, serializable benchmark contracts. Truth is never embedded in prompts."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

LABELS = (
    "STATION_KEEPING", "COLLISION_AVOIDANCE", "RELOCATION", "COOP_RENDEZVOUS",
    "NONCOOP_RPO", "ORBIT_RAISING", "PLANE_CHANGE", "DISPOSAL",
    "FRAGMENTATION", "SATELLITE_SEPARATION", "NO_MANEUVER",
)
ARCHETYPES = ("GEO-PROX", "LEO-PHASE", "LEO-CAM", "LEO-PLANE", "FRAG-CAT", "GEO-DISP", "LEO-ALT")
INTEGRATED = ARCHETYPES[:5]
TASKS = {a: ("intent", "param", "risk") if a in ("GEO-PROX", "LEO-PHASE", "LEO-PLANE")
         else ("intent", "risk") if a == "FRAG-CAT" else ("intent", "param") for a in ARCHETYPES}
EXPECTED_LABELS = {
    "GEO-PROX": ("NONCOOP_RPO", "COOP_RENDEZVOUS", "STATION_KEEPING", "NO_MANEUVER"),
    "LEO-PHASE": ("NONCOOP_RPO", "RELOCATION", "STATION_KEEPING", "NO_MANEUVER"),
    "LEO-CAM": ("COLLISION_AVOIDANCE", "STATION_KEEPING", "NO_MANEUVER", "STATION_KEEPING"),
    "LEO-PLANE": ("PLANE_CHANGE", "STATION_KEEPING", "PLANE_CHANGE", "NO_MANEUVER"),
    "FRAG-CAT": ("SATELLITE_SEPARATION", "FRAGMENTATION", "FRAGMENTATION", "NO_MANEUVER"),
    "GEO-DISP": ("DISPOSAL", "RELOCATION", "STATION_KEEPING", "NO_MANEUVER"),
    "LEO-ALT": ("ORBIT_RAISING", "DISPOSAL", "STATION_KEEPING", "NO_MANEUVER"),
}
EXPECTED_RISKS = {"GEO-PROX": ("HIGH", "MEDIUM", "LOW", "LOW"),
                  "LEO-PHASE": ("HIGH", "MEDIUM", "LOW", "LOW"),
                  "LEO-PLANE": ("HIGH", "LOW", "MEDIUM", "LOW"),
                  "FRAG-CAT": ("LOW", "MEDIUM", "HIGH", "LOW")}


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Burn(StrictModel):
    epoch: str
    interval: int = Field(ge=1)
    dv_T_mps: float = 0.0
    dv_N_mps: float = 0.0
    u_deg: float = 0.0

    @field_validator("epoch")
    @classmethod
    def utc_epoch(cls, value: str) -> str:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset() != timezone.utc.utcoffset(stamp):
            raise ValueError("epoch must be UTC ISO-8601")
        return value


class ParamAnswer(StrictModel):
    maneuver_detected: bool = Field(strict=True)
    first_burn_interval: int | None = Field(default=None, ge=1, strict=True)
    direction: Literal["T+", "T-", "N+", "N-"] | None = None
    total_dv_mps: float | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def complete_detection(self):
        values = (self.first_burn_interval, self.direction, self.total_dv_mps)
        if self.maneuver_detected != all(v is not None for v in values) or (
            not self.maneuver_detected and any(v is not None for v in values)
        ):
            raise ValueError("detected requires all parameters; undetected requires null parameters")
        return self


class Item(StrictModel):
    item_id: str
    family_id: str
    archetype: Literal["GEO-PROX", "LEO-PHASE", "LEO-CAM", "LEO-PLANE", "FRAG-CAT", "GEO-DISP", "LEO-ALT"]
    archetype_group: Literal["integrated", "physical_control"]
    variant: int = Field(ge=1, le=4)
    task: Literal["intent", "param", "risk"]
    snr_tier: Literal["high", "medium", "low"]
    split: Literal["dev", "test", "dryrun"]
    claim_type: str
    claim_consistent: bool | None = Field(strict=True)
    options: dict[str, str] | None
    prompt_full: str
    prompt_ctx_only: str
    prompt_obs_only: str
    prompt_q_only: str
    truth: dict[str, Any]
    ref_from_prompt: dict[str, Any]
    prop_tol_mps: float = Field(ge=0)
    dv_sigma_mps: float = Field(ge=0)
    noise_sigmas: dict[str, float]
    simulation: dict[str, Any]
    attempt: int = Field(ge=0)

    @model_validator(mode="after")
    def claim_nullability(self):
        if self.claim_type == "no_notice" and self.claim_consistent is not None:
            raise ValueError("no_notice requires claim_consistent=null")
        if self.claim_type != "no_notice" and self.claim_consistent is None:
            raise ValueError("active claim requires boolean claim_consistent")
        return self
