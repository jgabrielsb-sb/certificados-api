import pytest
from datetime import date, timedelta

from certificados_app.api.v1.repos import (
    document_repo,
    supplier_repo,
    document_type_repo,
)
from certificados_app.api.v1.models.dto_document import (
    DocumentCreateRepo,
    DocumentFilter,
)
from certificados_app.db.schemas.schemas import DocumentSchema


def _create_supplier(session, cnpj: str):
    from certificados_app.api.v1.models.dto_supplier import SupplierCreate
    return supplier_repo.create(SupplierCreate(cnpj=cnpj), session)


def _create_document_type(session, name: str):
    from certificados_app.api.v1.models.dto_document_type import DocumentTypeCreate
    return document_type_repo.create(DocumentTypeCreate(name=name), session)


class TestCreateDocumentRepo:

    def _clean_database(self, db_session):
        from certificados_app.db.schemas import DocumentSchema, SupplierSchema, DocumentTypeSchema
        db_session.query(DocumentSchema).delete()
        db_session.query(SupplierSchema).delete()
        db_session.query(DocumentTypeSchema).delete()
        db_session.flush()

    def test_create_document_success(self, db_session):
        # Arrange
        self._clean_database(db_session)
        supplier = _create_supplier(db_session, "12345678000190")
        doc_type = _create_document_type(db_session, "Certificado Caixa")

        doc = DocumentCreateRepo(
            supplier_id=supplier.id,
            document_type_id=doc_type.id,
            identifier="ABC-123",
            expiration_date=date.today() + timedelta(days=365),
            pdf_path="path/to/pdf",
        )

        # Act
        result = document_repo.create(doc, db_session)

        # Assert
        assert result is not None
        assert result.id is not None
        assert result.supplier_id == supplier.id
        assert result.document_type_id == doc_type.id
        assert result.identifier == "ABC-123"

        # Verify in DB
        from certificados_app.db.schemas import DocumentSchema
        db_doc = db_session.query(DocumentSchema).filter_by(id=result.id).first()
        assert db_doc is not None
        assert db_doc.identifier == "ABC-123"

    def test_create_document_return_type(self, db_session):
        # Arrange
        self._clean_database(db_session)
        supplier = _create_supplier(db_session, "11122233000144")
        doc_type = _create_document_type(db_session, "Licença Ambiental")

        doc = DocumentCreateRepo(
            supplier_id=supplier.id,
            document_type_id=doc_type.id,
            identifier="XYZ-999",
            expiration_date=date.today() + timedelta(days=30),
            pdf_path="path/to/pdf",
        )

        # Act
        result = document_repo.create(doc, db_session)

        # Assert
        from certificados_app.db.schemas import DocumentSchema
        assert isinstance(result, DocumentSchema)
        assert isinstance(result.id, int)


class TestGetDocumentRepo:

    def _clean_database(self, db_session):
        from certificados_app.db.schemas import DocumentSchema, SupplierSchema, DocumentTypeSchema
        db_session.query(DocumentSchema).delete()
        db_session.query(SupplierSchema).delete()
        db_session.query(DocumentTypeSchema).delete()
        db_session.flush()

    def _seed_documents(self, db_session):
        supplier1 = _create_supplier(db_session, "11111111000111")
        supplier2 = _create_supplier(db_session, "22222222000122")
        dtype1 = _create_document_type(db_session, "Certidão Negativa")
        dtype2 = _create_document_type(db_session, "Alvará")

        docs = [
            DocumentCreateRepo(
                supplier_id=supplier1.id,
                document_type_id=dtype1.id,
                identifier="DOC-001",
                expiration_date=date.today() + timedelta(days=10),
                pdf_path="path/to/pdf",
            ),
            DocumentCreateRepo(
                supplier_id=supplier1.id,
                document_type_id=dtype2.id,
                identifier="DOC-002",
                expiration_date=date.today() + timedelta(days=20),
                pdf_path="path/to/pdf",
            ),
            DocumentCreateRepo(
                supplier_id=supplier2.id,
                document_type_id=dtype1.id,
                identifier="DOC-003",
                expiration_date=date.today() + timedelta(days=30),
                pdf_path="path/to/pdf",
            ),
        ]

        created = [document_repo.create(d, db_session) for d in docs]
        return created, supplier1, supplier2, dtype1, dtype2

    def test_get_by_id_success(self, db_session):
        # Arrange
        self._clean_database(db_session)
        created, *_ = self._seed_documents(db_session)
        doc_id = created[0].id

        # Act
        result = document_repo.get_by_id(doc_id, db_session)

        # Assert
        assert result is not None
        assert result.id == doc_id

    def test_get_by_id_not_found(self, db_session):
        # Arrange
        self._clean_database(db_session)

        # Act
        result = document_repo.get_by_id(999999, db_session)

        # Assert
        assert result is None

    def test_get_filter_by_supplier_id(self, db_session):
        # Arrange
        self._clean_database(db_session)
        created, supplier1, *_ = self._seed_documents(db_session)

        # Act
        doc_filter = DocumentFilter(supplier_id=supplier1.id)
        items, total = document_repo.get(doc_filter, db_session)

        # Assert
        assert total == 2
        assert all(d.supplier_id == supplier1.id for d in items)

    def test_get_filter_by_document_type_id(self, db_session):
        # Arrange
        self._clean_database(db_session)
        created, *_rest = self._seed_documents(db_session)
        _, _, dtype1, _ = _rest

        # Act
        doc_filter = DocumentFilter(document_type_id=dtype1.id)
        items, total = document_repo.get(doc_filter, db_session)

        # Assert
        assert total == 2
        assert all(d.document_type_id == dtype1.id for d in items)

    def test_get_filter_by_identifier(self, db_session):
        # Arrange
        self._clean_database(db_session)
        created, *_ = self._seed_documents(db_session)

        # Act
        doc_filter = DocumentFilter(identifier="DOC-002")
        items, total = document_repo.get(doc_filter, db_session)

        # Assert
        assert total == 1
        assert items[0].identifier == "DOC-002"

    def test_get_filter_by_expiration_date(self, db_session):
        # Arrange
        self._clean_database(db_session)
        created, *_ = self._seed_documents(db_session)
        exact_date = created[0].expiration_date

        # Act
        doc_filter = DocumentFilter(expiration_date=exact_date)
        items, total = document_repo.get(doc_filter, db_session)

        # Assert
        assert total >= 1
        assert all(d.expiration_date == exact_date for d in items)

    def test_get_filter_by_expiration_date_range(self, db_session):
        # Arrange
        self._clean_database(db_session)
        created, *_ = self._seed_documents(db_session)
        start = date.today() + timedelta(days=15)
        end = date.today() + timedelta(days=35)

        # Act
        # Note: uses current DTO field names
        doc_filter = DocumentFilter(
            expiraton_date_start_date=start,
            expiration_date_end_date=end,
        )
        items, total = document_repo.get(doc_filter, db_session)

        # Assert
        assert total >= 1
        for d in items:
            assert d.expiration_date >= start
            assert d.expiration_date <= end

class TestGetByIdentifierRepo:

    def _clean_database(self, db_session):
        from certificados_app.db.schemas import DocumentSchema, SupplierSchema, DocumentTypeSchema
        db_session.query(DocumentSchema).delete()
        db_session.query(SupplierSchema).delete()
        db_session.query(DocumentTypeSchema).delete()
        db_session.flush()

    def _seed_documents(self, db_session):
        supplier1 = _create_supplier(db_session, "11111111000111")
        supplier2 = _create_supplier(db_session, "22222222000122")
        dtype1 = _create_document_type(db_session, "Certidão Negativa")
        dtype2 = _create_document_type(db_session, "Alvará")

        docs = [
            DocumentCreateRepo(
                supplier_id=supplier1.id,
                document_type_id=dtype1.id,
                identifier="DOC-001",
                expiration_date=date.today() + timedelta(days=10),
                pdf_path="path/to/pdf",
            ),
            DocumentCreateRepo(
                supplier_id=supplier1.id,
                document_type_id=dtype2.id,
                identifier="DOC-002",
                expiration_date=date.today() + timedelta(days=20),
                pdf_path="path/to/pdf",
            ),
            DocumentCreateRepo(
                supplier_id=supplier2.id,
                document_type_id=dtype1.id,
                identifier="DOC-003",
                expiration_date=date.today() + timedelta(days=30),
                pdf_path="path/to/pdf",
            ),
        ]

        created = [document_repo.create(d, db_session) for d in docs]
        return created, supplier1, supplier2, dtype1, dtype2

    def test_get_by_identifier_when_document_exists(self, db_session):
        self._clean_database(db_session)
        self._seed_documents(db_session)

        document = document_repo.get_by_identifier("DOC-003", db_session)

        assert isinstance(document, DocumentSchema)
        assert document.identifier == "DOC-003"

    def test_get_by_identifier_when_document_does_not_exist(self, db_session):
        self._clean_database(db_session)
        self._seed_documents(db_session)

        document = document_repo.get_by_identifier("NON EXISTENT", db_session)

        assert document is None



