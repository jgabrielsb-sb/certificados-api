from typing import List, Tuple
from datetime import datetime, timezone

from certificados_app.api.v1.models import dto_supplier 

from certificados_app.db.schemas import SupplierSchema
from sqlalchemy.orm import Session

def create(
    supplier: dto_supplier.SupplierCreate,
    session: Session
) -> dto_supplier.SupplierResponse:
    """
    Create a new supplier
    Arguments:
        supplier: The supplier to create
        session: The database session
    """
    now = datetime.now(timezone.utc)
    db_supplier = SupplierSchema(
        **supplier.model_dump(),
        created_at=now,
        updated_at=now
    )
    session.add(db_supplier)
    session.flush()
    return db_supplier

def get(
    supplier_filter: dto_supplier.SupplierFilter,
    session: Session
) -> Tuple[List[dto_supplier.SupplierResponse], int]:
    """
    Get all suppliers based on the filter
    Arguments:
        supplier_filter: The filter to apply to the suppliers
        session: Database session
    Returns:
        A list of suppliers and the total number of items
    """
    query = session.query(SupplierSchema)

    if supplier_filter.cnpj:
        query = query.filter(
            SupplierSchema.cnpj == supplier_filter.cnpj,
        )

    # Apply pagination
    total_items = query.count()
    offset = (supplier_filter.page - 1) * supplier_filter.limit
    query = query.offset(offset).limit(supplier_filter.limit)
    return query.all(), total_items

def get_by_id(
    supplier_id: int,
    session: Session
) -> dto_supplier.SupplierResponse:
    """
    Get a supplier by id
    Arguments:
        supplier_id: The id of the supplier to get
        session: The database session
    Returns:
        The supplier if found, None otherwise
    """
    return session.query(
        SupplierSchema
    ).filter(SupplierSchema.id == supplier_id).first()

def get_supplier_by_cnpj(
    cnpj: str,
    session: Session
) -> dto_supplier.SupplierResponse:
    """
    Get a supplier by cnpj
    Arguments:
        cnpj: The cnpj of the supplier to get
        session: The database session
    Returns:
        The supplier if found, None otherwise
    """
    return session.query(
        SupplierSchema
    ).filter(SupplierSchema.cnpj == cnpj).first()




