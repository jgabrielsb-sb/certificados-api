from pydantic import BaseModel


class Supplier(BaseModel):
    """
    The supplier model.
    """
    cnpj: str