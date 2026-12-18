from pydantic import BaseModel, ConfigDict
from datetime import datetime
class AuditLogResponse(BaseModel):
    id: int
    actor_user_id: int
    action: str
    target_type: str
    target_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)