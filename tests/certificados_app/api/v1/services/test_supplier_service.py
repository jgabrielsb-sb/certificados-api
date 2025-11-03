from datetime import datetime
from certificados_app.api.v1.models import dto_supplier
from certificados_app.api.v1.services import supplier_service
from certificados_app.api.v1.models import dto_responses
from certificados_app.api.v1.services.exceptions import (
    NotFoundException, 
    ConflictException
)

import pytest

    
def _clean_database(db_session):
    """Helper method to clean the database before each test"""
    from certificados_app.db.schemas import SupplierSchema
    db_session.query(SupplierSchema).delete()
    db_session.flush()

def _create_test_suppliers(db_session):
    """Helper method to create test logs with different properties"""
    test_suppliers = [
        dto_supplier.SupplierCreate(
            cnpj="12345678008191"
        ),
        dto_supplier.SupplierCreate(
            cnpj="12345678000192"
        ),
        dto_supplier.SupplierCreate(
            cnpj="12345678000193"
        ),
        dto_supplier.SupplierCreate(
            cnpj="12345678000194"
        ),
        dto_supplier.SupplierCreate(
            cnpj="12345678000195"
        )
    ]
    
    created_suppliers = []
    for supplier_data in test_suppliers:
        result = supplier_service.create_supplier(supplier_data, db_session)
        created_suppliers.append(result)
    
    return created_suppliers

class TestCreateSupplierService:
    def test_if_returns_correct_response(self, db_session):
        _clean_database(db_session)
        
        supplier_create = dto_supplier.SupplierCreate(
            cnpj="12345678000190"
        )

        response = supplier_service.create_supplier(
            supplier_create,
            db_session
        )

        assert isinstance(response, dto_supplier.SupplierResponse)
        
        assert response.id == 1
        assert response.cnpj == supplier_create.cnpj

    def test_if_supplier_already_exists_returns_conflict_exception(self, db_session):
        _clean_database(db_session)
        _create_test_suppliers(db_session)

        supplier_create = dto_supplier.SupplierCreate(
            cnpj="12345678008191"
        )
        
        with pytest.raises(ConflictException) as e:
            supplier_service.create_supplier(
                supplier_create,
                db_session
            )

        assert e.value.resource == "cnpj"
        assert e.value.identifier == supplier_create.cnpj
        assert e.value.object == "supplier"

class TestGetSuppliersService:
    def test_if_no_filter_returns_correct_response(self, db_session):
        _clean_database(db_session)
        _create_test_suppliers(db_session)

        supplier_filter = dto_supplier.SupplierFilter()

        response = supplier_service.get_suppliers(
            supplier_filter,
            db_session
        )
        
        # meta tests
        assert isinstance(response.meta, dto_responses.PageMeta)
        meta = response.meta
        assert meta.page == 1
        assert meta.per_page == 10
        assert meta.total_items == 5
        assert meta.total_pages == 1
        assert meta.has_next == False
        assert meta.has_previous == False

        # data tests
        assert isinstance(response, dto_responses.PaginatedResponse)

        for supplier in response.data:
            assert isinstance(supplier, dto_supplier.SupplierResponse)

    def test_if_cnpj_filter_returns_correct_response_when_supplier_does_not_exist(self, db_session):
        _clean_database(db_session)
        _create_test_suppliers(db_session)

        supplier_filter = dto_supplier.SupplierFilter(
            cnpj="12345678000190"
        )

        response = supplier_service.get_suppliers(
            supplier_filter,
            db_session
        )

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)

        assert response.meta.page == 1
        assert response.meta.per_page == 10
        assert response.meta.total_items == 0
        assert response.meta.total_pages == 1
        assert response.meta.has_next == False
        assert response.meta.has_previous == False

        
    def test_if_cnpj_filter_returns_correct_response_when_supplier_exists(self, db_session):
        _clean_database(db_session)
        _create_test_suppliers(db_session)

        supplier_filter = dto_supplier.SupplierFilter(
            cnpj="12345678000193"
        )

        response = supplier_service.get_suppliers(
            supplier_filter,
            db_session
        )

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)

        assert response.meta.page == 1
        assert response.meta.per_page == 10
        assert response.meta.total_items == 1
        assert response.meta.total_pages == 1
        assert response.meta.has_next == False
        assert response.meta.has_previous == False

class TestGetSupplierByIdService:
    def test_if_supplier_does_not_exist_returns_404(self, db_session):
        _clean_database(db_session)
        _create_test_suppliers(db_session)

        supplier_id = 99999999999999

        with pytest.raises(NotFoundException):
            supplier_service.get_supplier_by_id(supplier_id, db_session)

    def test_if_supplier_exists_returns_correct_response(self, db_session):
        _clean_database(db_session)
        
        supplier_create = dto_supplier.SupplierCreate(
            cnpj="12345678000191"
        )

        supplier = supplier_service.create_supplier(
            supplier_create, 
            db_session
        )

        response = supplier_service.get_supplier_by_id(supplier.id, db_session)

        assert isinstance(response, dto_supplier.SupplierResponse)
        assert response.id == supplier.id
        assert response.cnpj == "12345678000191"


        