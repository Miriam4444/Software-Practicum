import hashlib
import json
import logging

from pymongo.errors import DuplicateKeyError

from model.Users import User
from model.waterdata import Waterdata, WaterdataCreate
from service.weather import lookup

log = logging.getLogger(__name__)

class WaterdataCreationError(Exception):
    pass

class MissingFieldMembers(Exception):
    pass

# creator is optional until the frontend has login. When given, the creator is
# added to the front of fieldMembers.
# Returns (waterdata, created). created is False when the same reading was
# already stored, e.g. the phone retried an upload after losing signal.
async def create_waterdata(data: WaterdataCreate, creator: User | None = None) -> tuple[Waterdata, bool]:
    others = [m.strip() for m in data.fieldMembers.split(",") if m.strip()]
    if creator:
        members = [creator.name] + [m for m in others if m != creator.name]
    else:
        members = others
    if not members:
        raise MissingFieldMembers("fieldMembers is required until login exists")

    fields = data.model_dump(mode="json", exclude={"fieldMembers"})
    fields["fieldMembers"] = members
    fingerprint = hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()

    existing = await Waterdata.find_one(Waterdata.fingerprint == fingerprint)
    if existing:
        log.info(f"duplicate upload {fingerprint[:12]}, returning {existing.id}")
        return existing, False

    # Weather comes after the duplicate check, so a retry never calls the API,
    # and after the fingerprint, so the API's answer can't make a retry look new.
    stored = data.model_dump(exclude={"fieldMembers"})
    if data.latitude is not None and data.longitude is not None and data.sampledAt:
        for k, v in (await lookup(data.latitude, data.longitude, data.sampledAt) or {}).items():
            # what the field team entered wins; the API only fills gaps
            if stored[k] is None:
                stored[k] = v

    waterdata = Waterdata(**stored, fieldMembers=", ".join(members), fingerprint=fingerprint)
    try:
        await waterdata.insert()
    except DuplicateKeyError:
        # two identical uploads raced past the find_one above
        return await Waterdata.find_one(Waterdata.fingerprint == fingerprint), False
    except Exception as e:
        log.exception("waterdata insert failed")
        raise WaterdataCreationError("Error Creating Waterdata") from e
    log.info(f"stored waterdata {waterdata.id} from {data.source.value} / {data.station}")
    return waterdata, True

# Newest first. id breaks ties between readings stored in the same millisecond.
async def list_waterdata(limit: int, skip: int) -> list[Waterdata]:
    return await Waterdata.find_all().sort(-Waterdata.created, -Waterdata.id).skip(skip).limit(limit).to_list()
