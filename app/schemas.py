"""Contrato público: datos originales posteriores a la transacción."""
import math
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

Money = Annotated[float, Field(ge=0, le=1e15, allow_inf_nan=False, strict=True)]

class Transaction(BaseModel):
    model_config = ConfigDict(extra='forbid', json_schema_extra={'examples': [{
        'type':'TRANSFER','amount':100.0,'oldbalanceOrg':100.0,'newbalanceOrig':0.0,
        'nameDest':'C123','oldbalanceDest':0.0,'newbalanceDest':100.0}]})
    type: Literal['CASH_IN','CASH_OUT','DEBIT','PAYMENT','TRANSFER']
    amount: Money
    oldbalanceOrg: Money
    newbalanceOrig: Money
    nameDest: Annotated[str, Field(pattern=r'^[CM][0-9]+$', max_length=64, strict=True)]
    oldbalanceDest: Money
    newbalanceDest: Money

    @model_validator(mode='after')
    def representable_ratio(self):
        if self.oldbalanceOrg:
            ratio=self.amount/self.oldbalanceOrg
            if not math.isfinite(ratio) or ratio>3.4028234663852886e38:
                raise ValueError('El ratio monto/saldo excede la representación float32 del modelo')
        return self

class Prediction(BaseModel):
    score: float
    is_fraud: bool
    threshold: float
    model_name: str
    model_version: str
    model_sha256: str
    prediction_moment: Literal['post_transaction']='post_transaction'
    score_calibrated: bool=False
