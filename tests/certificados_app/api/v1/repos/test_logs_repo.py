import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from certificados_app.api.v1.repos import logs_repo
from certificados_app.api.v1.models.dto_logs import LogCreate
from certificados_app.core.enum import Level, Status


class TestCreateLogsRepo:
    
    def test_create_log_success(self, db_session):
        """Test creating a log with all required fields"""
        # Arrange
        log_data = LogCreate(
            timestamp=datetime.now(),
            facility="test_facility",
            event_name="test_event",
            level=Level.INFO,
            message="Test log message",
            status=Status.SUCCESS,
            details={"key": "value"},
            result={"success": True}
        )
        
        # Act
        result = logs_repo.create(log_data, db_session)
        
        # Assert
        assert result is not None
        assert result.id is not None
        assert result.timestamp == log_data.timestamp
        assert result.facility == log_data.facility
        assert result.event_name == log_data.event_name
        assert result.level == log_data.level
        assert result.message == log_data.message
        assert result.status == log_data.status
        assert result.details == log_data.details
        assert result.result == log_data.result
        
        # Verify it was actually saved to database
        db_session.commit()
        db_log = db_session.query(logs_repo.LogSchema).filter_by(id=result.id).first()
        assert db_log is not None
        assert db_log.facility == log_data.facility
    
    def test_create_log_minimal_data(self, db_session):
        """Test creating a log with only required fields"""
        # Arrange
        log_data = LogCreate(
            timestamp=datetime.now(),
            facility="minimal_facility",
            event_name="minimal_event",
            level=Level.DEBUG,
            status=Status.SUCCESS,
            message="Minimal log message"
        )
        
        # Act
        result = logs_repo.create(log_data, db_session)
        
        # Assert
        assert result is not None
        assert result.id is not None
        assert result.facility == log_data.facility
        assert result.event_name == log_data.event_name
        assert result.level == log_data.level
        assert result.message == log_data.message
        assert result.status == log_data.status
        assert result.details is None
        assert result.result is None
    
    def test_create_log_all_levels(self, db_session):
        """Test creating logs with all different levels"""
        levels = [Level.DEBUG, Level.INFO, Level.WARNING, Level.ERROR, Level.CRITICAL]
        
        for level in levels:
            # Arrange
            log_data = LogCreate(
                timestamp=datetime.now(),
                facility=f"facility_{level.value}",
                event_name=f"event_{level.value}",
                level=level,
                message=f"Message for {level.value}",
                status=Status.SUCCESS,
            )
            
            # Act
            result = logs_repo.create(log_data, db_session)
            
            # Assert
            assert result.level == level.value
    
    def test_create_log_all_statuses(self, db_session):
        """Test creating logs with all different statuses"""
        statuses = [Status.SUCCESS, Status.FAILURE]
        
        for status in statuses:
            # Arrange
            log_data = LogCreate(
                timestamp=datetime.now(),
                facility=f"facility_{status.value}",
                event_name=f"event_{status.value}",
                level=Level.INFO,
                message=f"Message for {status.value}",
                status=status
            )
            
            # Act
            result = logs_repo.create(log_data, db_session)
            
            # Assert
            assert result.status == status.value
    
    def test_create_log_with_complex_metadata(self, db_session):
        """Test creating a log with complex metadata and details"""
        # Arrange
        complex_details = {
            "user_id": 123,
            "request_id": "req-456",
            "nested": {
                "level1": {
                    "level2": "deep_value"
                }
            },
            "array": [1, 2, 3, "string"]
        }
        
        complex_result = {
            "processed": True,
            "count": 42,
            "errors": []
        }
        
        log_data = LogCreate(
            timestamp=datetime.now(),
            facility="complex_facility",
            event_name="complex_event",
            level=Level.INFO,
            message="Complex log message",
            status=Status.SUCCESS,
            details=complex_details,
            result=complex_result
        )
        
        # Act
        result = logs_repo.create(log_data, db_session)
        
        # Assert
        assert result.details == complex_details
        assert result.result == complex_result
    
    def test_create_log_return_type(self, db_session):
        """Test that create returns the correct type"""
        # Arrange
        log_data = LogCreate(
            timestamp=datetime.now(),
            facility="type_test",
            event_name="type_test_event",
            level=Level.INFO,
            message="Type test message",
            status=Status.SUCCESS,
        )
        
        # Act
        result = logs_repo.create(log_data, db_session)
        
        # Assert
        assert isinstance(result, logs_repo.LogSchema)
        assert hasattr(result, 'id')
        assert isinstance(result.id, int)
    
    def test_create_log_database_integrity(self, db_session):
        """Test that the log is properly saved to the database"""
        # Arrange
        log_data = LogCreate(
            timestamp=datetime.now(),
            facility="db_test",
            event_name="db_test_event",
            level=Level.INFO,
            message="Database test message",
            status=Status.SUCCESS,
        )
        
        # Act
        result = logs_repo.create(log_data, db_session)
        db_session.commit()
        
        # Assert - Query the database directly
        from certificados_app.db.schemas import LogSchema
        db_log = db_session.query(LogSchema).filter_by(id=result.id).first()
        
        assert db_log is not None
        assert db_log.facility == log_data.facility
        assert db_log.event_name == log_data.event_name
        assert db_log.level == log_data.level
        assert db_log.message == log_data.message
        assert db_log.created_at is not None
        assert db_log.updated_at is not None