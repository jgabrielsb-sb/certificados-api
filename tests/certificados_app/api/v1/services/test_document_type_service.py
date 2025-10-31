import pytest

from certificados_app.api.v1.models import (
    dto_document_type,
    dto_responses,
)
from certificados_app.api.v1.services import document_type_service
from certificados_app.api.v1.services.exceptions import NotFoundException


def _clean_database(db_session):
    from certificados_app.db.schemas import DocumentTypeSchema
    db_session.query(DocumentTypeSchema).delete()
    db_session.flush()


def _create_test_document_types(db_session):
    types = [
        dto_document_type.DocumentTypeCreate(name="Certificado Caixa"),
        dto_document_type.DocumentTypeCreate(name="Certidão Negativa"),
        dto_document_type.DocumentTypeCreate(name="Alvará"),
        dto_document_type.DocumentTypeCreate(name="Licença Ambiental"),
        dto_document_type.DocumentTypeCreate(name="Atestado Sanitário"),
    ]
    created = []
    for t in types:
        created.append(document_type_service.create_document_type(t, db_session))
    return created


class TestCreateDocumentTypeService:
    def test_if_returns_correct_response(self, db_session):
        _clean_database(db_session)

        create_dto = dto_document_type.DocumentTypeCreate(name="Certificado Caixa")

        response = document_type_service.create_document_type(create_dto, db_session)

        assert isinstance(response, dto_document_type.DocumentTypeResponse)
        assert response.id == 1
        assert response.name == create_dto.name


class TestGetDocumentTypeService:
    def test_no_filter_returns_paginated_response(self, db_session):
        _clean_database(db_session)
        _create_test_document_types(db_session)

        filt = dto_document_type.DocumentTypeFilter()
        response = document_type_service.get_document_type(filt, db_session)

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)

        meta = response.meta
        assert meta.page == 1
        assert meta.per_page == 10
        assert meta.total_items == 5
        assert meta.total_pages == 1
        assert meta.has_next is False
        assert meta.has_previous is False

        for item in response.data:
            assert isinstance(item, dto_document_type.DocumentTypeResponse)

    def test_name_filter_returns_empty_when_not_found(self, db_session):
        _clean_database(db_session)
        _create_test_document_types(db_session)

        filt = dto_document_type.DocumentTypeFilter(name="Inexistente")
        response = document_type_service.get_document_type(filt, db_session)

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)
        assert response.meta.total_items == 0
        assert response.meta.total_pages == 1
        assert response.meta.page == 1
        assert len(response.data) == 0

    def test_name_filter_returns_single_when_exact_match(self, db_session):
        _clean_database(db_session)
        _create_test_document_types(db_session)

        filt = dto_document_type.DocumentTypeFilter(name="Alvará")
        response = document_type_service.get_document_type(filt, db_session)

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert response.meta.total_items == 1
        assert response.meta.total_pages == 1
        assert len(response.data) == 1
        assert response.data[0].name == "Alvará"


class TestGetDocumentTypeByIdService:
    def test_if_not_found_raises_404(self, db_session):
        _clean_database(db_session)

        with pytest.raises(NotFoundException) as e:
            document_type_service.get_document_type_by_id(999999, db_session)

        assert e.value.resource == "id"
        assert e.value.identifier == "999999"
        assert "id not found: 999999" in str(e.value) 
        assert "document_type" in str(e.value)

    def test_if_found_returns_correct_response(self, db_session):
        _clean_database(db_session)

        create_dto = dto_document_type.DocumentTypeCreate(name="Teste Serviço")
        created = document_type_service.create_document_type(create_dto, db_session)

        response = document_type_service.get_document_type_by_id(created.id, db_session)

        assert isinstance(response, dto_document_type.DocumentTypeResponse)
        assert response.id == created.id
        assert response.name == "Teste Serviço"


