from fastapi.testclient import TestClient

from certificados_app.api.main import create_app
from certificados_app.api.v1.models import (
    dto_document,
    dto_responses,
    dto_document_type,
    dto_supplier
)
from certificados_app.api.v1.services import (
    document_service,
    supplier_service,
    document_type_service
)

import pytest

from datetime import date

from certificados_app.api.v1.services.exceptions import NotFoundException

app = create_app()
client = TestClient(app)


class TestGetDocumentsController:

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

    def test_get_documents_without_query_parameters(
        self,
        monkeypatch,
        expected_response,
    ):
        def fake_get_documents(
            document_filter: dto_document.DocumentFilter,
            session,
        ):
            return expected_response

        monkeypatch.setattr(document_service, "get_documents", fake_get_documents)

        response = client.get("api/v1/documents")

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")

    def test_get_documents_with_query_parameters(
        self,
        monkeypatch,
        expected_response,
    ):
        def fake_get_documents(
            document_filter: dto_document.DocumentFilter,
            session,
        ):
            return expected_response

        monkeypatch.setattr(document_service, "get_documents", fake_get_documents)

        response = client.get(
            "api/v1/documents",
            params={
                "supplier_id": 1,
                "document_type_id": 2,
                "identifier": "ABC123",
                "page": 1,
                "limit": 3,
            },
        )

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")


class TestCreateDocumentController:

    def test_create_document_invalid_data(self):
        response = client.post(
            "api/v1/documents/",
            json="invalid_data",
        )

        assert response.status_code == 422
        assert "Invalid request body or parameters" in response.json()["message"]

    def test_create_document_with_not_found_supplier(
        self,
        monkeypatch
    ):
        supplier_id = 1
        document_type_id = 1

        document_create = dto_document.DocumentCreate(
            supplier_id=supplier_id,
            document_type_id=document_type_id,
            identifier="ABC123",
            expiration_date=date(2025,1,1),
            base64_pdf=b"%PDF-1.0"
        )

        def fake_get_supplier_by_id(
            supplier_id: int,
            session,
        ):
            raise NotFoundException(
                resource="id",
                identifier=supplier_id,
                object="supplier"
            )

        def fake_get_document_type_by_id(
            document_type_id: int,
            session,
        ):
            return dto_document_type.DocumentTypeResponse(
                id=document_type_id,
                name="test",
            )

        monkeypatch.setattr(supplier_service, "get_supplier_by_id", fake_get_supplier_by_id)
        monkeypatch.setattr(document_type_service, "get_document_type_by_id", fake_get_document_type_by_id)
        
        response = client.post(
            "api/v1/documents/",
            json=document_create.model_dump(mode="json"),
        )

        assert response.status_code == 404
        assert "id not found" in response.json()["message"]
        assert "supplier" in response.json()["message"]

    def test_create_document_with_not_found_document_type(
        self,
        monkeypatch
    ):
        supplier_id = 1
        document_type_id = 1

        document_create = dto_document.DocumentCreate(
            supplier_id=1,
            document_type_id=1,
            identifier="ABC123",
            expiration_date=date(2025,1,1),
            base64_pdf=b"%PDF-1.0"
        )

        def fake_get_supplier_by_id(
            supplier_id: int,
            session,
        ):
            return dto_supplier.SupplierResponse(
                id=supplier_id,
                cnpj="12345678912"
            )

        def fake_get_document_type_by_id(
            document_type_id: int,
            session,
        ):
            raise NotFoundException(
                resource="id",
                identifier=document_type_id,
                object="document_type"
            )

        monkeypatch.setattr(supplier_service, "get_supplier_by_id", fake_get_supplier_by_id)
        monkeypatch.setattr(document_type_service, "get_document_type_by_id", fake_get_document_type_by_id)
        
        response = client.post(
            "api/v1/documents/",
            json=document_create.model_dump(mode="json"),
        )

        assert response.status_code == 404
        assert "id not found" in response.json()["message"]
        assert "document_type" in response.json()["message"]

    def test_create_document_sucess(
        self,
        monkeypatch,
    ):
        def fake_create_document(
            document: dto_document.DocumentCreate,
            session,
        ):
            return dto_document.DocumentResponse(
                id=1,
                supplier_id=1,
                document_type_id=1,
                identifier="1",
                expiration_date=date(2025,1,1),
                base64_pdf=b"%PDF-1.0"
            )

        monkeypatch.setattr(document_service, "create_document", fake_create_document)
       
        
        response = client.post(
            "api/v1/documents/",
            json=dto_document.DocumentCreate(
                supplier_id=1,
                document_type_id=1,
                identifier="1",
                expiration_date=date(2025,1,1),
                base64_pdf=b"%PDF-1.0"
            ).model_dump(mode="json"),
        )

        assert response.status_code == 201

class TestGetDocumentByIdController:

    def test_get_document_by_id_not_found(
        self,
        monkeypatch
    ):
        def fake_get_document_by_id(
            document_id: int,
            session,
        ):
            raise NotFoundException(
                resource="id",
                identifier=document_id,
                object="document"
            )
        
        monkeypatch.setattr(document_service, "get_document_by_id", fake_get_document_by_id)

        response = client.get(
            "api/v1/documents/1",
        )

        assert response.status_code == 404
        assert "id not found" in response.json()["message"]
        assert "document" in response.json()["message"]

    def test_get_document_by_id_success(
        self,
        monkeypatch
    ):
        def fake_get_document_by_id(
            document_id: int,
            session,
        ):
            return dto_document.DocumentResponse(
                id=1,
                supplier_id=1,
                document_type_id=1,
                identifier="1",
                expiration_date=date(2025,1,1),
                base64_pdf=b"%PDF-1.0"
            )
        
        monkeypatch.setattr(document_service, "get_document_by_id", fake_get_document_by_id)

        response = client.get(
            "api/v1/documents/1",
        )

        assert response.status_code == 200