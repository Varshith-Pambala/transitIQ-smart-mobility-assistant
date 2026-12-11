from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import User, UserPreference
from app.schemas.schemas import (
    LanguagePreferenceUpdate,
    UserPreferenceOut,
    UserPreferenceUpdate,
)

router = APIRouter(prefix="/api/preferences", tags=["Preferences & Language"])


def _get_or_create_pref(db: Session, user: User) -> UserPreference:
    pref = db.query(UserPreference).filter(UserPreference.user_id == user.id).first()
    if not pref:
        pref = UserPreference(
            user_id=user.id,
            preferred_language="en",
            preferred_bike_model="Hero Splendor Plus",
            default_mileage_kmpl=40.0,
            preferred_petrol_city=user.home_city or "Hyderabad",
            preferred_petrol_price=107.41,
        )
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return pref


@router.get("/language")
def get_language_preference(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get authenticated user's persisted UI language preference (en, te, or hi)."""
    pref = _get_or_create_pref(db, current_user)
    return {"preferred_language": pref.preferred_language}


@router.put("/language")
def update_language_preference(
    payload: LanguagePreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Persist UI language preference (en, te, or hi) for the authenticated user."""
    pref = _get_or_create_pref(db, current_user)
    pref.preferred_language = payload.preferred_language
    db.commit()
    db.refresh(pref)
    return {"preferred_language": pref.preferred_language}


@router.get("", response_model=UserPreferenceOut)
def get_user_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all user mobility preferences (language, bike model, mileage, petrol city/price)."""
    return _get_or_create_pref(db, current_user)


@router.put("", response_model=UserPreferenceOut)
def update_user_preferences(
    payload: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user mobility preferences."""
    pref = _get_or_create_pref(db, current_user)
    if payload.preferred_language is not None:
        pref.preferred_language = payload.preferred_language
    if payload.preferred_bike_model is not None:
        pref.preferred_bike_model = payload.preferred_bike_model.strip()
    if payload.default_mileage_kmpl is not None:
        pref.default_mileage_kmpl = round(payload.default_mileage_kmpl, 2)
    if payload.preferred_petrol_city is not None:
        pref.preferred_petrol_city = payload.preferred_petrol_city.strip()
    if payload.preferred_petrol_price is not None:
        pref.preferred_petrol_price = round(payload.preferred_petrol_price, 2)
    db.commit()
    db.refresh(pref)
    return pref
