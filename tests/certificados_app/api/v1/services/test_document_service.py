import pytest
import tempfile
import os
from datetime import date, timedelta
from pathlib import Path
import base64

from certificados_app.api.v1.models import (
    dto_document,
    dto_document_type,
    dto_supplier,
    dto_responses,
)
from certificados_app.api.v1.services import (
    supplier_service,
    document_type_service,
)
from certificados_app.api.v1.services import document_service
from certificados_app.api.v1.services.exceptions import (
    NotFoundException,
    InvalidFileException,
    ConflictException,
)



def _clean_database(db_session):
    from certificados_app.db.schemas import DocumentSchema, SupplierSchema, DocumentTypeSchema
    db_session.query(DocumentSchema).delete()
    db_session.query(SupplierSchema).delete()
    db_session.query(DocumentTypeSchema).delete()
    db_session.flush()


def _create_supplier(db_session, cnpj: str):
    return supplier_service.create_supplier(dto_supplier.SupplierCreate(cnpj=cnpj), db_session)


def _create_document_type(db_session, name: str):
    # Note: service uses create_supplier naming for document type creation
    return document_type_service.create_document_type(dto_document_type.DocumentTypeCreate(name=name), db_session)


@pytest.fixture
def pdf_files_dir():
    """Create a temporary directory for PDF files"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


def _seed_documents(db_session, pdf_files_dir):
    s1 = _create_supplier(db_session, "11111111000111")
    s2 = _create_supplier(db_session, "22222222000122")
    t1 = _create_document_type(db_session, "Certidão Negativa")
    t2 = _create_document_type(db_session, "Alvará")

    pdf_content = b"%PDF-1.0"
    base64_encoded = base64.b64encode(pdf_content).decode("utf-8")

    docs = [
        dto_document.DocumentCreate(
            supplier_id=s1.id,
            document_type_id=t1.id,
            identifier="DOC-001",
            expiration_date=date.today() + timedelta(days=10),
            base64_pdf=base64_encoded,
        ),
        dto_document.DocumentCreate(
            supplier_id=s1.id,
            document_type_id=t2.id,
            identifier="DOC-002",
            expiration_date=date.today() + timedelta(days=20),
            base64_pdf=base64_encoded,
        ),
        dto_document.DocumentCreate(
            supplier_id=s2.id,
            document_type_id=t1.id,
            identifier="DOC-003",
            expiration_date=date.today() + timedelta(days=30),
            base64_pdf=base64_encoded,
        ),
    ]

    created = [document_service.create_document(d, db_session, pdf_files_dir=pdf_files_dir) for d in docs]
    return created, s1, s2, t1, t2


class TestCreateDocumentService:
    def test_if_returns_correct_response(self, db_session, pdf_files_dir):
        _clean_database(db_session)

        supplier = _create_supplier(db_session, "12345678000190")
        doc_type = _create_document_type(db_session, "Certificado Caixa")

        pdf_content = b"%PDF-1.0"
        base64_encoded = base64.b64encode(pdf_content).decode("utf-8")

        create_dto = dto_document.DocumentCreate(
            supplier_id=supplier.id,
            document_type_id=doc_type.id,
            identifier="ABC-123",
            expiration_date=date.today() + timedelta(days=365),
            base64_pdf=base64_encoded,
        )

        response = document_service.create_document(create_dto, db_session, pdf_files_dir=pdf_files_dir)

        assert isinstance(response, dto_document.DocumentResponse)
        assert response.id == 1
        assert response.supplier_id == supplier.id
        assert response.document_type_id == doc_type.id
        assert response.identifier == "ABC-123"
        assert response.base64_pdf == base64_encoded
        
        # Verify file was created
        expected_file_name = f"{supplier.cnpj}_{doc_type.name.replace(' ', '_')}_{create_dto.identifier}.pdf"
        expected_file_path = Path(pdf_files_dir).joinpath(expected_file_name)
        assert expected_file_path.exists()
        
        # Verify file content
        with open(expected_file_path, "rb") as f:
            file_content = f.read()
        assert file_content == pdf_content

    def test_if_returns_not_found_exception_if_document_type_does_not_exist(
        self,
        db_session,
        pdf_files_dir
    ):
        _clean_database(db_session)
        supplier = _create_supplier(db_session, cnpj="test")
        pdf_content = b"%PDF-1.0"
        base64_encoded = base64.b64encode(pdf_content).decode("utf-8")

        with pytest.raises(NotFoundException) as e:
            document_service.create_document(
                dto_document.DocumentCreate(
                    supplier_id=supplier.id,
                    document_type_id=100000,
                    expiration_date=date(2025, 1, 1),
                    identifier="123",
                    base64_pdf=base64_encoded,
                ),
                db_session,
                pdf_files_dir=pdf_files_dir
            )
        assert "document_type" in str(e.value)
        assert "id" in str(e.value)

    def test_if_raises_invalid_file_exception_when_pdf_is_invalid(
        self,
        db_session,
        pdf_files_dir
    ):
        _clean_database(db_session)
        supplier = _create_supplier(db_session, "12345678000190")
        doc_type = _create_document_type(db_session, "Certificado Caixa")

        pdf_content = b"%INVALID-PDF-CONTENT"
        base64_encoded = base64.b64encode(pdf_content).decode("utf-8")

        with pytest.raises(InvalidFileException) as e:
            document_service.create_document(
                dto_document.DocumentCreate(
                    supplier_id=supplier.id,
                    document_type_id=doc_type.id,
                    identifier="ABC-123",
                    expiration_date=date.today() + timedelta(days=365),
                    base64_pdf=base64_encoded,
                ),
                db_session,
                pdf_files_dir=pdf_files_dir
            )
        assert "PDF" in str(e.value)
        assert e.value.message == "The document file must be a PDF"

    def test_if_raises_conflict_exception_when_identifier_already_exists(
        self,
        db_session,
        pdf_files_dir
    ):
        _clean_database(db_session)
        supplier = _create_supplier(db_session, "12345678000190")
        doc_type = _create_document_type(db_session, "Certificado Caixa")

        pdf_content = b"%PDF-1.0"
        base64_encoded = base64.b64encode(pdf_content).decode("utf-8")

        # Create first document
        document_service.create_document(
            dto_document.DocumentCreate(
                supplier_id=supplier.id,
                document_type_id=doc_type.id,
                identifier="ABC-123",
                expiration_date=date.today() + timedelta(days=365),
                base64_pdf=base64_encoded,
            ),
            db_session,
            pdf_files_dir=pdf_files_dir
        )

        # Try to create document with same identifier
        with pytest.raises(ConflictException) as e:
            document_service.create_document(
                dto_document.DocumentCreate(
                    supplier_id=supplier.id,
                    document_type_id=doc_type.id,
                    identifier="ABC-123",
                    expiration_date=date.today() + timedelta(days=365),
                    base64_pdf=base64_encoded,
                ),
                db_session,
                pdf_files_dir=pdf_files_dir
            )
        assert e.value.resource == "identifier"
        assert e.value.identifier == "ABC-123"
        assert e.value.object == "document"
        assert "identifier" in str(e.value)
        assert "ABC-123" in str(e.value)


class TestGetDocumentsService:
    def test_no_filter_returns_paginated_response(self, db_session, pdf_files_dir):
        _clean_database(db_session)
        _seed_documents(db_session, pdf_files_dir)

        filt = dto_document.DocumentFilter()
        response = document_service.get_documents(filt, db_session)

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)

        meta = response.meta
        assert meta.page == 1
        assert meta.per_page == 10
        assert meta.total_items == 3
        assert meta.total_pages == 1
        assert meta.has_next is False
        assert meta.has_previous is False

        for item in response.data:
            assert isinstance(item, dto_document.DocumentResponse)
            assert item.base64_pdf == base64.b64encode(b"%PDF-1.0").decode("utf-8")
            assert isinstance(item.base64_pdf, str)

    def test_filter_by_supplier_id(self, db_session, pdf_files_dir):
        _clean_database(db_session)
        created, s1, *_ = _seed_documents(db_session, pdf_files_dir)

        filt = dto_document.DocumentFilter(supplier_id=s1.id)
        response = document_service.get_documents(filt, db_session)

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert response.meta.total_items == 2
        assert all(d.supplier_id == s1.id for d in response.data)
        assert all(isinstance(d.base64_pdf, str) for d in response.data)
        assert all(d.base64_pdf == base64.b64encode(b"%PDF-1.0").decode("utf-8") for d in response.data)

    def test_filter_by_document_type_id(self, db_session, pdf_files_dir):
        _clean_database(db_session)
        created, *_rest = _seed_documents(db_session, pdf_files_dir)
        _, _, t1, _t2 = _rest

        filt = dto_document.DocumentFilter(document_type_id=t1.id)
        response = document_service.get_documents(filt, db_session)

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert response.meta.total_items == 2
        assert all(d.document_type_id == t1.id for d in response.data)
        assert all(isinstance(d.base64_pdf, str) for d in response.data)
        assert all(d.base64_pdf == base64.b64encode(b"%PDF-1.0").decode("utf-8") for d in response.data)

    def test_filter_by_identifier(self, db_session, pdf_files_dir):
        _clean_database(db_session)
        created, *_ = _seed_documents(db_session, pdf_files_dir)

        filt = dto_document.DocumentFilter(identifier="DOC-002")
        response = document_service.get_documents(filt, db_session)

        assert response.meta.total_items == 1
        assert response.data[0].identifier == "DOC-002"
        assert isinstance(response.data[0].base64_pdf, str)
        assert response.data[0].base64_pdf == base64.b64encode(b"%PDF-1.0").decode("utf-8")


class TestGetDocumentByIdService:
    def test_if_not_found_raises_404(self, db_session):
        _clean_database(db_session)

        with pytest.raises(NotFoundException) as e:
            document_service.get_document_by_id(999999, db_session)

        assert e.value.resource == "id"
        assert "id not found: 999999" in str(e.value)
        assert "document" in str(e.value)

    def test_if_found_returns_correct_response(self, db_session, pdf_files_dir):
        _clean_database(db_session)
        created, *_ = _seed_documents(db_session, pdf_files_dir)

        response = document_service.get_document_by_id(created[0].id, db_session)

        assert isinstance(response, dto_document.DocumentResponse)
        assert response.id == created[0].id
        assert response.identifier == created[0].identifier
        assert isinstance(response.base64_pdf, str)
        #assert response.base64_pdf == base64.b64encode(b"%PDF-1.0").decode("utf-8")


