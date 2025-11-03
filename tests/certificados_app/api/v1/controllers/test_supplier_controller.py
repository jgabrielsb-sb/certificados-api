from fastapi.testclient import TestClient

from certificados_app.api.main import create_app
from certificados_app.api.v1.models import (
    dto_supplier,
    dto_responses,
)
from certificados_app.api.v1.services import supplier_service

import pytest

from certificados_app.api.v1.services.exceptions import (
    NotFoundException,
    ConflictException
)

app = create_app()
client = TestClient(app)

class TestCreateSupplierController:

    def test_create_supplier_sucess(
        self,
        monkeypatch,
    ):
        def fake_create_supplier(
            supplier_create: dto_supplier.SupplierCreate,
            session,
        ):
            return dto_supplier.SupplierResponse(
                id=1,
                cnpj="12345678912",
            )

        monkeypatch.setattr(supplier_service, "create_supplier", fake_create_supplier)

        supplier_create = dto_supplier.SupplierCreate(
            cnpj="12345678912"
        )

        response = client.post(
            "api/v1/suppliers/", 
            json=supplier_create.model_dump(mode="json")
        )

        assert response.status_code == 201

    def test_create_supplier_invalid_data(self):
        response = client.post(
            "api/v1/suppliers/",
            json="invalid_data"
        )

        assert response.status_code == 422
        
        assert "Invalid request body or parameters" in response.json()["message"]

    def test_create_supplier_when_supplier_already_exists(
        self,
        monkeypatch,
    ):
        def fake_create_supplier(
            supplier_create: dto_supplier.SupplierCreate,
            session,
        ):
            raise ConflictException(
                resource="cnpj",
                identifier="12345678912",
                object="supplier"
            )

        monkeypatch.setattr(supplier_service, "create_supplier", fake_create_supplier)

        supplier_create = dto_supplier.SupplierCreate(
            cnpj="12345678912"
        )

        response = client.post(
            "api/v1/suppliers/",
            json=supplier_create.model_dump(mode="json")
        )

        assert response.status_code == 409
        assert response.json()["status_code"] == 409
        assert "supplier" in response.json()["message"]
        assert "cnpj" in response.json()["message"]
        assert "12345678912" in response.json()["message"]

class TestGetSupplierController:

    @pytest.fixture
    def expected_response(self):
        return dto_responses.PaginatedResponse(
            data=[],
            meta=dto_responses.PageMeta(
                    page=1,
                    per_page=3,
                    total_items=0,
                    total_pages=0,
                    has_next=False,
                    has_previous=False
                )
        )

    def test_get_logs_without_query_parameters(
        self,
        monkeypatch,
        expected_response
    ):
        def fake_get_suppliers(
            supplier_filter: dto_supplier.SupplierFilter,
            session
        ):
            return expected_response

        monkeypatch.setattr(supplier_service, "get_suppliers", fake_get_suppliers)

        response = client.get("api/v1/suppliers/")

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")


    def test_get_logs_with_query_parameters(
        self,
        monkeypatch,
        expected_response
    ):
        def fake_get_suppliers(
            supplier_filter: dto_supplier.SupplierFilter,
            session
        ):
            return expected_response

        monkeypatch.setattr(supplier_service, "get_suppliers", fake_get_suppliers)

        response = client.get(
            "api/v1/suppliers",
            params={
                "cnpj":"12345678912"
            })

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")

class TestGetSupplierByID:
    def test_get_supplier_by_id_when_not_found(
        self,
        monkeypatch,
    ):
        supplier_id = 1000000

        def fake_get_supplier_by_id(
            supplier_id: int,
            session,
        ):
            raise NotFoundException(
                resource="id",
                identifier=supplier_id
            )

        monkeypatch.setattr(
            supplier_service, 
            "get_supplier_by_id",
            fake_get_supplier_by_id
        )

        response = client.get(f"/api/v1/suppliers/{supplier_id}")

        assert response.status_code == 404
        assert response.json()["status_code"] == 404
        assert response.json()["message"] == f"id not found: {supplier_id}"

    def test_get_supplier_by_id_when_found(
        self,
        monkeypatch,
    ):
        supplier_id = 1

        supplier_response = dto_supplier.SupplierResponse(
            id=supplier_id,
            cnpj="12345678912"
        )

        def fake_get_supplier_by_id(
            supplier_id: int,
            session,
        ):
            return supplier_response

        monkeypatch.setattr(supplier_service, "get_supplier_by_id", fake_get_supplier_by_id)

        response = client.get(f"/api/v1/suppliers/{supplier_id}")

        assert response.status_code == 200
        assert response.json() == supplier_response.model_dump(mode="json")
 
        
    


       
