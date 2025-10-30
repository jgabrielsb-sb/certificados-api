import pytest
from sqlalchemy.exc import IntegrityError

from certificados_app.api.v1.repos import document_type_repo
from certificados_app.api.v1.models.dto_document_type import (
    DocumentTypeCreate,
    DocumentTypeFilter,
)
from certificados_app.core.models import dto_document_type


class TestCreateDocumentTypeRepo:
    
    def test_create_document_type_success(self, db_session):
        """Test creating a document type with valid name"""
        # Arrange
        doc_type_data = DocumentTypeCreate(name="Certificado Caixa")
        
        # Act
        result = document_type_repo.create(doc_type_data, db_session)
        
        # Assert
        assert result is not None
        assert result.id is not None
        assert result.name == doc_type_data.name
        
        # Verify it was actually saved to database
        from certificados_app.db.schemas import DocumentTypeSchema
        db_doc_type = db_session.query(DocumentTypeSchema).filter_by(id=result.id).first()
        assert db_doc_type is not None
        assert db_doc_type.name == doc_type_data.name
    
    def test_create_document_type_database_integrity(self, db_session):
        """Ensure timestamps are set and record persisted"""
        # Arrange
        doc_type_data = DocumentTypeCreate(name="Alvará Funcionamento")
        
        # Act
        result = document_type_repo.create(doc_type_data, db_session)
        db_session.flush()
        
        # Assert - Query the database directly
        from certificados_app.db.schemas import DocumentTypeSchema
        db_doc_type = db_session.query(DocumentTypeSchema).filter_by(id=result.id).first()
        
        assert db_doc_type is not None
        assert db_doc_type.name == doc_type_data.name
        assert db_doc_type.created_at is not None
        assert db_doc_type.updated_at is not None
    
    def test_create_document_type_return_type(self, db_session):
        """Test that create returns the correct type"""
        # Arrange
        doc_type_data = DocumentTypeCreate(name="Certidão Negativa")
        
        # Act
        result = document_type_repo.create(doc_type_data, db_session)
        
        # Assert
        from certificados_app.db.schemas import DocumentTypeSchema
        assert isinstance(result, DocumentTypeSchema)
        assert hasattr(result, 'id')
        assert isinstance(result.id, int)
        assert hasattr(result, 'name')
        assert isinstance(result.name, str)
    
    def test_create_document_type_unique_name_constraint(self, db_session):
        """Test that name must be unique"""
        # Arrange
        doc_type_data = DocumentTypeCreate(name="Certificado Digital")
        
        # Act - Create first document type
        document_type_repo.create(doc_type_data, db_session)
        db_session.flush()
        
        # Act - Try to create duplicate name
        duplicate = DocumentTypeCreate(name="Certificado Digital")
        
        # Assert - Should raise IntegrityError
        with pytest.raises(IntegrityError):
            document_type_repo.create(duplicate, db_session)
            db_session.flush()


class TestGetDocumentTypesRepo:
    
    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import DocumentTypeSchema
        db_session.query(DocumentTypeSchema).delete()
        db_session.flush()
    
    def _create_test_document_types(self, db_session):
        """Helper method to create test document types"""
        names = [
            "Certificado Caixa",
            "Certidão Negativa",
            "Alvará",
            "Licença Ambiental",
            "Atestado Sanitário",
        ]
        created = []
        for n in names:
            result = document_type_repo.create(DocumentTypeCreate(name=n), db_session)
            created.append(result)
        return created

    def test_get_all_document_types_no_filter(self, db_session):
        """Test getting all document types without any filter"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_document_types(db_session)
        
        # Act
        doc_filter = DocumentTypeFilter(name=None)
        items, total_items = document_type_repo.get(doc_filter, db_session)
        
        # Assert
        assert total_items == 5
        assert len(items) == 5
        assert all(item.id is not None for item in items)
        assert all(item.name is not None for item in items)

    def test_get_document_types_by_name_exact(self, db_session):
        """Test getting document types filtered by exact name"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_document_types(db_session)
        
        # Act
        doc_filter = DocumentTypeFilter(name="Alvará")
        items, total_items = document_type_repo.get(doc_filter, db_session)
        
        # Assert
        # Note: repository uses ilike with contains; exact should still match 1
        assert total_items == 1
        assert len(items) == 1
        assert items[0].name == "Alvará"

    def test_get_document_types_by_name_partial(self, db_session):
        """Test getting document types filtered by partial name (ilike)"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_document_types(db_session)
        
        # Act
        doc_filter = DocumentTypeFilter(name="Certi")
        items, total_items = document_type_repo.get(doc_filter, db_session)
        
        # Assert
        # Expect both "Certificado Caixa" and "Certidão Negativa" to match
        assert total_items == 2
        names = {i.name for i in items}
        assert {"Certificado Caixa", "Certidão Negativa"} == names

    def test_get_document_types_pagination(self, db_session):
        """Test getting document types with pagination"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_document_types(db_session)
        
        # Act - First page
        doc_filter = DocumentTypeFilter(name=None, page=1, limit=2)
        page1, total1 = document_type_repo.get(doc_filter, db_session)
        
        # Act - Second page
        doc_filter = DocumentTypeFilter(name=None, page=2, limit=2)
        page2, total2 = document_type_repo.get(doc_filter, db_session)
        
        # Assert
        assert total1 == 5
        assert total2 == 5
        assert len(page1) == 2
        assert len(page2) == 2
        ids1 = {i.id for i in page1}
        ids2 = {i.id for i in page2}
        assert ids1.isdisjoint(ids2)

    def test_get_document_types_pagination_last_page(self, db_session):
        """Test getting document types on the last page"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_document_types(db_session)
        
        # Act - Last page (page 3 with limit 2 should have 1 item)
        doc_filter = DocumentTypeFilter(name=None, page=3, limit=2)
        items, total_items = document_type_repo.get(doc_filter, db_session)
        
        # Assert
        assert total_items == 5
        assert len(items) == 1

    def test_get_document_types_not_found(self, db_session):
        """Test filtering returns no results for unmatched name"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_document_types(db_session)
        
        # Act
        doc_filter = DocumentTypeFilter(name="Inexistente")
        items, total_items = document_type_repo.get(doc_filter, db_session)
        
        # Assert
        assert total_items == 0
        assert len(items) == 0

class TestDocumentTypeGetByIDRepo:
    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import DocumentTypeSchema
        db_session.query(DocumentTypeSchema).delete()
        db_session.flush()

    def test_get_document_type_by_id_success(self, db_session):
        """Test getting a document type by id"""
        # Arrange
        self._clean_database(db_session)

        document_type_create = DocumentTypeCreate(
            name="test"
        )

        result = document_type_repo.create(document_type_create, db_session)
        document_type_id = result.id
        
        # Act
        document_type = document_type_repo.get_by_id(document_type_id, db_session)
        
        # Assert
        assert document_type is not None
        assert document_type.id == document_type_id
        assert document_type.name == "test"

    def test_get_document_type_by_id_not_found(self, db_session):
        """Test getting a document type by id that does not exist"""
        # Arrange
        self._clean_database(db_session)
        document_type_id = 1
        
        # Act
        document_type = document_type_repo.get_by_id(document_type_id, db_session)
        
        # Assert
        assert document_type is None
        