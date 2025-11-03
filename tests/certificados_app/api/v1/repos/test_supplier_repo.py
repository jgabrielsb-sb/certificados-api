import pytest
from sqlalchemy.exc import IntegrityError

from certificados_app.api.v1.repos import supplier_repo
from certificados_app.api.v1.models.dto_supplier import (
    SupplierCreate, 
    SupplierFilter
)

class TestCreateSupplierRepo:
    
    def test_create_supplier_success(self, db_session):
        """Test creating a supplier with valid CNPJ"""
        # Arrange
        supplier_data = SupplierCreate(
            cnpj="12345678000190"
        )
        
        # Act
        result = supplier_repo.create(supplier_data, db_session)
        
        # Assert
        assert result is not None
        assert result.id is not None
        assert result.cnpj == supplier_data.cnpj
        
        # Verify it was actually saved to database
        from certificados_app.db.schemas import SupplierSchema
        db_supplier = db_session.query(SupplierSchema).filter_by(id=result.id).first()
        assert db_supplier is not None
        assert db_supplier.cnpj == supplier_data.cnpj
    
    def test_create_supplier_database_integrity(self, db_session):
        """Test that the supplier is properly saved to the database"""
        # Arrange
        supplier_data = SupplierCreate(
            cnpj="98765432000111"
        )
        
        # Act
        result = supplier_repo.create(supplier_data, db_session)
        db_session.flush()
        
        # Assert - Query the database directly
        from certificados_app.db.schemas import SupplierSchema
        db_supplier = db_session.query(SupplierSchema).filter_by(id=result.id).first()
        
        assert db_supplier is not None
        assert db_supplier.cnpj == supplier_data.cnpj
        assert db_supplier.created_at is not None
        assert db_supplier.updated_at is not None
    
    def test_create_supplier_return_type(self, db_session):
        """Test that create returns the correct type"""
        # Arrange
        supplier_data = SupplierCreate(
            cnpj="11122233000144"
        )
        
        # Act
        result = supplier_repo.create(supplier_data, db_session)
        
        # Assert
        from certificados_app.db.schemas import SupplierSchema
        assert isinstance(result, SupplierSchema)
        assert hasattr(result, 'id')
        assert isinstance(result.id, int)
        assert hasattr(result, 'cnpj')
        assert isinstance(result.cnpj, str)
    
    def test_create_supplier_unique_cnpj_constraint(self, db_session):
        """Test that CNPJ must be unique"""
        # Arrange
        supplier_data = SupplierCreate(
            cnpj="55566677000188"
        )
        
        # Act - Create first supplier
        supplier_repo.create(supplier_data, db_session)
        db_session.flush()
        
        # Act - Try to create duplicate CNPJ
        duplicate_supplier = SupplierCreate(
            cnpj="55566677000188"
        )
        
        # Assert - Should raise IntegrityError
        with pytest.raises(IntegrityError):
            supplier_repo.create(duplicate_supplier, db_session)
            db_session.flush()


class TestGetSuppliersRepo:
    
    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import SupplierSchema
        db_session.query(SupplierSchema).delete()
        db_session.flush()
    
    def _create_test_suppliers(self, db_session):
        """Helper method to create test suppliers"""
        test_suppliers = [
            SupplierCreate(cnpj="11111111000111"),
            SupplierCreate(cnpj="22222222000122"),
            SupplierCreate(cnpj="33333333000133"),
            SupplierCreate(cnpj="44444444000144"),
            SupplierCreate(cnpj="55555555000155"),
        ]
        
        created_suppliers = []
        for supplier_data in test_suppliers:
            result = supplier_repo.create(supplier_data, db_session)
            created_suppliers.append(result)
        
        return created_suppliers

    def test_get_all_suppliers_no_filter(self, db_session):
        """Test getting all suppliers without any filter"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_suppliers(db_session)
        
        # Act
        supplier_filter = SupplierFilter(cnpj=None)
        suppliers, total_items = supplier_repo.get(supplier_filter, db_session)
        
        # Assert
        assert total_items == 5
        assert len(suppliers) == 5
        assert all(supplier.id is not None for supplier in suppliers)
        assert all(supplier.cnpj is not None for supplier in suppliers)

    def test_get_suppliers_by_cnpj(self, db_session):
        """Test getting suppliers filtered by CNPJ"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_suppliers(db_session)
        
        # Act
        supplier_filter = SupplierFilter(cnpj="11111111000111")
        suppliers, total_items = supplier_repo.get(supplier_filter, db_session)
        
        # Assert
        assert total_items == 1
        assert len(suppliers) == 1
        assert suppliers[0].cnpj == "11111111000111"

    def test_get_suppliers_by_cnpj_not_found(self, db_session):
        """Test getting suppliers with CNPJ that doesn't exist"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_suppliers(db_session)
        
        # Act
        supplier_filter = SupplierFilter(cnpj="99999999000199")
        suppliers, total_items = supplier_repo.get(supplier_filter, db_session)
        
        # Assert
        assert total_items == 0
        assert len(suppliers) == 0

    def test_get_suppliers_pagination(self, db_session):
        """Test getting suppliers with pagination"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_suppliers(db_session)
        
        # Act - First page
        supplier_filter = SupplierFilter(cnpj=None, page=1, limit=2)
        suppliers_page1, total_items1 = supplier_repo.get(supplier_filter, db_session)
        
        # Act - Second page
        supplier_filter = SupplierFilter(cnpj=None, page=2, limit=2)
        suppliers_page2, total_items2 = supplier_repo.get(supplier_filter, db_session)
        
        # Assert
        assert total_items1 == 5
        assert total_items2 == 5
        assert len(suppliers_page1) == 2
        assert len(suppliers_page2) == 2
        
        # Ensure no overlap between pages
        page1_ids = {supplier.id for supplier in suppliers_page1}
        page2_ids = {supplier.id for supplier in suppliers_page2}
        assert page1_ids.isdisjoint(page2_ids)

    def test_get_suppliers_pagination_last_page(self, db_session):
        """Test getting suppliers on the last page"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_suppliers(db_session)
        
        # Act - Last page (page 3 with limit 2 should have 1 item)
        supplier_filter = SupplierFilter(cnpj=None, page=3, limit=2)
        suppliers, total_items = supplier_repo.get(supplier_filter, db_session)
        
        # Assert
        assert total_items == 5
        assert len(suppliers) == 1


class TestGetSupplierByIdRepo:
    
    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import SupplierSchema
        db_session.query(SupplierSchema).delete()
        db_session.flush()
    
    def _create_test_supplier(self, db_session):
        """Helper method to create a test supplier"""
        supplier_data = SupplierCreate(cnpj="12345678000190")
        return supplier_repo.create(supplier_data, db_session)
    
    def test_get_supplier_by_id_success(self, db_session):
        """Test getting a supplier by valid ID"""
        # Arrange
        self._clean_database(db_session)
        created_supplier = self._create_test_supplier(db_session)
        supplier_id = created_supplier.id
        
        # Act
        result = supplier_repo.get_by_id(supplier_id, db_session)
        
        # Assert
        assert result is not None
        assert result.id == supplier_id
        assert result.cnpj == "12345678000190"
    
    def test_get_supplier_by_id_not_found(self, db_session):
        """Test getting a supplier with non-existent ID"""
        # Arrange
        self._clean_database(db_session)
        
        # Act
        result = supplier_repo.get_by_id(99999, db_session)
        
        # Assert
        assert result is None
    
    def test_get_supplier_by_id_return_type(self, db_session):
        """Test that get_by_id returns the correct type"""
        # Arrange
        self._clean_database(db_session)
        created_supplier = self._create_test_supplier(db_session)
        
        # Act
        result = supplier_repo.get_by_id(created_supplier.id, db_session)
        
        # Assert
        from certificados_app.db.schemas import SupplierSchema
        assert isinstance(result, SupplierSchema)
        assert hasattr(result, 'id')
        assert hasattr(result, 'cnpj')
        assert isinstance(result.id, int)
        assert isinstance(result.cnpj, str)
    
    def test_get_supplier_by_id_database_integrity(self, db_session):
        """Test that get_by_id retrieves correct data from database"""
        # Arrange
        self._clean_database(db_session)
        supplier_data = SupplierCreate(cnpj="98765432000111")
        created_supplier = supplier_repo.create(supplier_data, db_session)
        db_session.flush()
        
        # Act
        result = supplier_repo.get_by_id(created_supplier.id, db_session)
        
        # Assert
        assert result is not None
        assert result.id == created_supplier.id
        assert result.cnpj == supplier_data.cnpj
        assert result.created_at is not None
        assert result.updated_at is not None

class TestGetSupplierByCnpjRepo:
    
    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import SupplierSchema
        db_session.query(SupplierSchema).delete()
        db_session.flush()
    
    def _create_test_supplier(self, db_session):
        """Helper method to create a test supplier"""
        supplier_data = SupplierCreate(cnpj="12345678000190")
        return supplier_repo.create(supplier_data, db_session)
    
    def test_get_supplier_by_cnpj_success(self, db_session):
        """Test getting a supplier by valid ID"""
        # Arrange
        self._clean_database(db_session)
        created_supplier = self._create_test_supplier(db_session)
        cnpj = created_supplier.cnpj
        
        # Act
        result = supplier_repo.get_supplier_by_cnpj(cnpj, db_session)
        
        # Assert
        assert result is not None
        assert result.cnpj == cnpj
        assert result.cnpj == "12345678000190"
    
    def test_get_supplier_by_cnpj_not_found(self, db_session):
        """Test getting a supplier with non-existent ID"""
        # Arrange
        self._clean_database(db_session)
        
        # Act
        result = supplier_repo.get_supplier_by_cnpj("99999999000199", db_session)
        
        # Assert
        assert result is None
    
    def test_get_supplier_by_cnpj_return_type(self, db_session):
        """Test that get_by_id returns the correct type"""
        # Arrange
        self._clean_database(db_session)
        created_supplier = self._create_test_supplier(db_session)
        
        # Act
        result = supplier_repo.get_supplier_by_cnpj(created_supplier.cnpj, db_session)
        
        # Assert
        from certificados_app.db.schemas import SupplierSchema
        assert isinstance(result, SupplierSchema)
        assert hasattr(result, 'id')
        assert hasattr(result, 'cnpj')
        assert isinstance(result.id, int)
        assert isinstance(result.cnpj, str)
    
    def test_get_supplier_by_cnpj_database_integrity(self, db_session):
        """Test that get_by_id retrieves correct data from database"""
        # Arrange
        self._clean_database(db_session)
        supplier_data = SupplierCreate(cnpj="98765432000111")
        created_supplier = supplier_repo.create(supplier_data, db_session)
        db_session.flush()
        
        # Act
        result = supplier_repo.get_supplier_by_cnpj(created_supplier.cnpj, db_session)
        
        # Assert
        assert result is not None
        assert result.cnpj == created_supplier.cnpj


