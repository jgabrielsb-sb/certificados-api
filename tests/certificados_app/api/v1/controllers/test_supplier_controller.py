from fastapi.testclient import TestClient

from certificados_app.api.main import create_app
from certificados_app.api.v1.models import (
    dto_supplier,
    dto_responses,
)
from certificados_app.api.v1.services import supplier_service

import pytest

app = create_app()
client = TestClient(app)

class TestCreateSupplierController:

    def test_create_supplier_sucess(self):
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

    

    


       
