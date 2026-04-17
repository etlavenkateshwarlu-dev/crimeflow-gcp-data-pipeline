from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CustomerRecord(BaseModel):
    customer_id: str
    full_name: str
    date_of_birth: Optional[datetime]
    risk_rating: Optional[str]
    pep_flag: Optional[bool]
    country_code: Optional[str]
    kyc_status: Optional[str]
    onboarded_date: Optional[datetime]