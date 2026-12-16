from datetime import date
from typing import Any, Dict, Optional
import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import PetrolPrice, User


async def resolve_city_petrol_price(
    db: Session,
    city: Optional[str] = None,
    state: Optional[str] = None,
    current_user: Optional[User] = None,
) -> Dict[str, Any]:
    """
    Resolve petrol price by city using:
    1. Optional external verified petrol API (if PETROL_API_URL & PETROL_API_KEY configured)
    2. Authenticated user's latest manual rate for that city
    3. Seeded configurable city/state reference estimate (never pretends to be live official rate)
    """
    settings = get_settings()
    clean_city = (city or "").strip()
    clean_state = (state or "").strip()

    # 1. Optional external API integration
    if settings.PETROL_API_URL and settings.PETROL_API_KEY and clean_city:
        try:
            async with httpx.AsyncClient(timeout=6.0) as client:
                resp = await client.get(
                    settings.PETROL_API_URL,
                    params={"city": clean_city, "state": clean_state},
                    headers={"Authorization": f"Bearer {settings.PETROL_API_KEY}"},
                )
                resp.raise_for_status()
                payload = resp.json()
                if "price_per_litre" in payload:
                    return {
                        "location_name": clean_city,
                        "state": clean_state or payload.get("state", ""),
                        "price_per_litre": round(float(payload["price_per_litre"]), 2),
                        "price_date": str(payload.get("price_date") or date.today().isoformat()),
                        "source_type": "external_api",
                        "source_note": payload.get("source_note") or "External fuel price provider",
                        "is_live": True,
                        "freshness_label": "Live provider response",
                    }
        except Exception:
            pass

    # 2. User-entered manual price for the city
    if current_user and clean_city:
        manual = (
            db.query(PetrolPrice)
            .filter(
                PetrolPrice.entered_by_user_id == current_user.id,
                PetrolPrice.location_name.ilike(f"%{clean_city}%"),
            )
            .order_by(PetrolPrice.price_date.desc(), PetrolPrice.id.desc())
            .first()
        )
        if manual:
            return {
                "location_name": manual.location_name,
                "state": manual.state,
                "price_per_litre": manual.price_per_litre,
                "price_date": manual.price_date.isoformat(),
                "source_type": "manual",
                "source_note": manual.source_note or "User-entered manual rate",
                "is_live": False,
                "freshness_label": f"Manual entry ({manual.price_date.isoformat()}) — editable",
            }

    # 3. City match from configurable reference estimates
    if clean_city:
        city_ref = (
            db.query(PetrolPrice)
            .filter(
                PetrolPrice.entered_by_user_id.is_(None),
                PetrolPrice.location_name.ilike(f"%{clean_city}%"),
            )
            .order_by(PetrolPrice.price_date.desc(), PetrolPrice.id.desc())
            .first()
        )
        if city_ref:
            return {
                "location_name": city_ref.location_name,
                "state": city_ref.state,
                "price_per_litre": city_ref.price_per_litre,
                "price_date": city_ref.price_date.isoformat(),
                "source_type": "reference_estimate",
                "source_note": city_ref.source_note,
                "is_live": False,
                "freshness_label": f"Configurable reference fallback ({city_ref.price_date.isoformat()}) — not a live pump feed",
            }

    # 4. State-level fallback from reference estimates
    if clean_state:
        state_ref = (
            db.query(PetrolPrice)
            .filter(
                PetrolPrice.entered_by_user_id.is_(None),
                PetrolPrice.state.ilike(f"%{clean_state}%"),
            )
            .order_by(PetrolPrice.id.asc())
            .first()
        )
        if state_ref:
            return {
                "location_name": clean_city or state_ref.location_name,
                "state": state_ref.state,
                "price_per_litre": state_ref.price_per_litre,
                "price_date": state_ref.price_date.isoformat(),
                "source_type": "state_fallback_estimate",
                "source_note": f"Based on {state_ref.state} reference rate ({state_ref.location_name}); edit with local pump price.",
                "is_live": False,
                "freshness_label": f"State fallback estimate ({state_ref.price_date.isoformat()}) — editable",
            }

    # 5. Default configurable fallback
    default_ref = (
        db.query(PetrolPrice)
        .filter(PetrolPrice.entered_by_user_id.is_(None), PetrolPrice.location_name == "Hyderabad")
        .first()
    )
    fallback_price = default_ref.price_per_litre if default_ref else 107.41
    fallback_date = default_ref.price_date.isoformat() if default_ref else date.today().isoformat()
    return {
        "location_name": clean_city or "Default",
        "state": clean_state or "Configurable Fallback",
        "price_per_litre": fallback_price,
        "price_date": fallback_date,
        "source_type": "configurable_fallback",
        "source_note": "Live petrol API unavailable and city not in reference list; using editable baseline rate.",
        "is_live": False,
        "freshness_label": "Configurable fallback estimate — verify & edit for your city",
    }
