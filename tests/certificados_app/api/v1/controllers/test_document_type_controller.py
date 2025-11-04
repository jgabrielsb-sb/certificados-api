from fastapi.testclient import TestClient

from certificados_app.api.main import create_app
from certificados_app.api.v1.models import (
    dto_document_type,
    dto_responses,
)
from certificados_app.api.v1.services import (
    document_type_service,
)

import pytest

from certificados_app.api.v1.services.exceptions import NotFoundException

app = create_app()
client = TestClient(app)


class TestGetDocumentTypesController:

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
                has_previous=False,
            ),
        )

    def test_get_document_types_without_query_parameters(
        self,
        monkeypatch,
        expected_response,
    ):
        def fake_get_document_type(
            document_type_filter: dto_document_type.DocumentTypeFilter,
            session,
        ):
            return expected_response

        monkeypatch.setattr(document_type_service, "get_document_type", fake_get_document_type)

        response = client.get("api/v1/document-types")

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")

    def test_get_document_types_with_query_parameters(
        self,
        monkeypatch,
        expected_response,
    ):
        def fake_get_document_type(
            document_type_filter: dto_document_type.DocumentTypeFilter,
            session,
        ):
            return expected_response

        monkeypatch.setattr(document_type_service, "get_document_type", fake_get_document_type)

        response = client.get(
            "api/v1/document-types",
            params={
                "name": "Certificado Caixa",
                "page": 1,
                "limit": 3,
            },
        )

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")


class TestCreateDocumentTypeController:

    def test_create_document_type_invalid_data(self):
        response = client.post(
            "api/v1/document-types/",
            json="invalid_data",
        )

        assert response.status_code == 422
        assert "Invalid request body or parameters" in response.json()["message"]

    def test_create_document_type_success(
        self,
        monkeypatch,
    ):
        def fake_create_supplier(
            document_type: dto_document_type.DocumentTypeCreate,
            session,
        ):
            return dto_document_type.DocumentTypeResponse(
                id=1,
                name="Certificado Caixa",
            )

        monkeypatch.setattr(document_type_service, "create_document_type", fake_create_supplier)
       
        
        response = client.post(
            "api/v1/document-types/",
            json=dto_document_type.DocumentTypeCreate(
                name="Certificado Caixa",
            ).model_dump(mode="json"),
        )

        assert response.status_code == 201


class TestGetDocumentTypeByIdController:

    def test_get_document_type_by_id_not_found(
        self,
        monkeypatch
    ):
        def fake_get_document_type_by_id(
            document_type_id: int,
            session,
        ):
            raise NotFoundException(
                resource="id",
                identifier=document_type_id,
                object="document_type"
            )
        
        monkeypatch.setattr(document_type_service, "get_document_type_by_id", fake_get_document_type_by_id)

        response = client.get(
            "api/v1/document-types/1",
        )

        assert response.status_code == 404
        assert "id not found" in response.json()["message"]
        assert "document_type" in response.json()["message"]

    def test_get_document_type_by_id_success(
        self,
        monkeypatch
    ):
        def fake_get_document_type_by_id(
            document_type_id: int,
            session,
        ):
            return dto_document_type.DocumentTypeResponse(
                id=1,
                name="Certificado Caixa",
            )
        
        monkeypatch.setattr(document_type_service, "get_document_type_by_id", fake_get_document_type_by_id)

        response = client.get(
            "api/v1/document-types/1",
        )

        assert response.status_code == 200

