# app/modules/quota/schemas.py

from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional
from pydantic import BaseModel


class QuotaItemOut(BaseModel):
    """Quota status for a single test type."""

    test_type: str
    used: int
    limit: int  # -1 = unlimited
    remaining: int  # -1 = unlimited
    resets_at: datetime
    window_type: str


class QuotaOut(BaseModel):
    """
    Quota status for all test types for a given user.
    {
        "tier": "free",
        "is_premium": false,
        "quotas": {
            "READING":   {"used": 2, "limit": 5, "remaining": 3, ...},
            "LISTENING": {"used": 1, "limit": 5, "remaining": 4, ...},
            "WRITING":   {"used": 0, "limit": 1, "remaining": 1, ...},
            "SPEAKING":  null   # not available on FREE tier
        }
    }
    """

    tier: str
    is_premium: bool
    quotas: Dict[str, Optional[QuotaItemOut]]

    model_config = {"from_attributes": True}


class QuotaConfigOut(BaseModel):
    """Admin view — quota config for a single tier + test type."""

    tier: str
    test_type: str
    limit: int
    window_type: str
    is_premium: bool
    description: Optional[str] = None

    model_config = {"from_attributes": True}


class QuotaConfigUpdate(BaseModel):
    limit: Optional[int] = None
    window_type: Optional[str] = None
    is_premium: Optional[bool] = None
    description: Optional[str] = None
