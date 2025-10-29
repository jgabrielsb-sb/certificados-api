from pydantic import (
    BaseModel, 
    Field
)

from certificados_app.core.models.dto_supplier import Supplier

from typing import Optional

class SupplierCreate(Supplier):
    """
    The supplier create model.
    """
    pass

class SupplierResponse(Supplier):
    """
    The supplier response model.
    """
    id: int = Field(..., description="The supplier id")

class SupplierFilter(BaseModel):
    """
    The supplier filter model.
    """
    cnpj: Optional[str] = Field(None, description="Filter suppliers by CNPJ (exact match)")
    
    page: Optional[int] = Field(
        1,
        ge=1,
        description="Page number for pagination (starts at 1)",
        examples=[1, 2, 3]
    )
    limit: Optional[int] = Field(
        10,
        ge=1,
        le=100,
        description="Number of items per page (max 100)",
        examples=[10, 20, 50]
    )
