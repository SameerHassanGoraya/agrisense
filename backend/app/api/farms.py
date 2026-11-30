from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import select

from app.api.dependencies import Auth, DbSession, require_roles
from app.models import Farm, FarmRecord, Role
from app.schemas.api import FarmRecordCreate, FarmRecordResponse

router = APIRouter(prefix="/farms/current", tags=["farm"])
WriteRecordAuth = Annotated[
    Auth,
    Depends(require_roles(Role.ADMIN, Role.OWNER, Role.SUPERVISOR, Role.WORKER)),
]


@router.get("", response_model=dict)
def current_farm(auth: Auth, db: DbSession) -> dict:
    farm = db.scalar(select(Farm).where(Farm.id == auth.membership.farm_id, Farm.is_active.is_(True)))
    return {"id": farm.id, "name": farm.name, "location": farm.location, "preferred_units": farm.preferred_units}


@router.get("/records", response_model=list[FarmRecordResponse])
def list_records(auth: Auth, db: DbSession) -> list[FarmRecord]:
    return list(db.scalars(select(FarmRecord).where(FarmRecord.farm_id == auth.membership.farm_id).order_by(FarmRecord.created_at)).all())


@router.post("/records", response_model=FarmRecordResponse, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: FarmRecordCreate,
    auth: WriteRecordAuth,
    db: DbSession,
) -> FarmRecord:
    record = FarmRecord(
        farm_id=auth.membership.farm_id,
        record_type=payload.record_type,
        notes=payload.notes,
        created_by=auth.user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/finance", dependencies=[Depends(require_roles(Role.ADMIN, Role.OWNER, Role.SUPERVISOR))])
def finance_placeholder() -> dict:
    return {"message": "Finance module reserved for the finance sprint"}
