from datetime import datetime
from typing import Optional

from pydantic import BaseModel

class TransactionRecord(BaseModel):
    transaction_id: str
    customer_id: str
    transaction_date: datetime
    amount: float
    currency_unit: str
    channel: str
    counterparty_id: str
    branch_code: Optional[str]