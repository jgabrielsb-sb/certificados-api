import pytest
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError

from certificados_app.api.v1.repos import logs_repo
from certificados_app.api.v1.models.dto_logs import LogCreate, LogFilter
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

class TestGetLogsRepo:
    
    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import LogSchema
        db_session.query(LogSchema).delete()
        db_session.flush()
    
    def _create_test_logs(self, db_session):
        """Helper method to create test logs with different properties"""
        test_logs = [
            LogCreate(
                timestamp=datetime.now() - timedelta(hours=3),
                facility="auth_service",
                event_name="user_login",
                level=Level.INFO,
                message="User logged in successfully",
                status=Status.SUCCESS,
                details={"user_id": 123, "ip": "192.168.1.1"}
            ),
            LogCreate(
                timestamp=datetime.now() - timedelta(hours=2),
                facility="payment_service",
                event_name="payment_processed",
                level=Level.INFO,
                message="Payment processed successfully",
                status=Status.SUCCESS,
                details={"amount": 100.0, "currency": "USD"}
            ),
            LogCreate(
                timestamp=datetime.now() - timedelta(hours=1),
                facility="auth_service",
                event_name="login_failed",
                level=Level.ERROR,
                message="Invalid credentials provided",
                status=Status.FAILURE,
                details={"attempts": 3, "ip": "192.168.1.2"}
            ),
            LogCreate(
                timestamp=datetime.now() - timedelta(minutes=30),
                facility="notification_service",
                event_name="email_sent",
                level=Level.DEBUG,
                message="Email notification sent",
                status=Status.SUCCESS,
                details={"recipient": "user@example.com"}
            ),
            LogCreate(
                timestamp=datetime.now() - timedelta(minutes=15),
                facility="database_service",
                event_name="connection_lost",
                level=Level.CRITICAL,
                message="Database connection lost",
                status=Status.FAILURE,
                details={"retry_count": 5}
            )
        ]
        
        created_logs = []
        for log_data in test_logs:
            result = logs_repo.create(log_data, db_session)
            created_logs.append(result)
        
        return created_logs

    def test_get_all_logs_no_filter(self, db_session):
        """Test getting all logs without any filter"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = LogFilter()
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 5
        assert all(log.id is not None for log in logs)

    def test_get_logs_by_date_range(self, db_session):
        """Test getting logs within a specific date range"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        start_date = datetime.now() - timedelta(hours=2, minutes=30)
        end_date = datetime.now() - timedelta(minutes=35)
        
        # Act
        log_filter = LogFilter(
            start_date=start_date,
            end_date=end_date
        )
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 2  # Should get 2 logs in this range (2 hours ago and 1 hour ago)
        for log in logs:
            assert log.timestamp >= start_date
            assert log.timestamp <= end_date
        
        # Verify we got the expected logs
        log_facilities = {log.facility for log in logs}
        expected_facilities = {"payment_service", "auth_service"}  # The 2 logs in range
        assert log_facilities == expected_facilities

    def test_get_logs_by_level(self, db_session):
        """Test getting logs filtered by level"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = LogFilter(level=Level.INFO)
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 2  # Should get 2 INFO level logs
        for log in logs:
            assert log.level == Level.INFO.value

    def test_get_logs_by_status(self, db_session):
        """Test getting logs filtered by status"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = LogFilter(status=Status.SUCCESS)
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 3  # Should get 3 SUCCESS status logs
        for log in logs:
            assert log.status == Status.SUCCESS.value

    def test_get_logs_by_facility(self, db_session):
        """Test getting logs filtered by facility"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = LogFilter(facility="auth_service")
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 2  # Should get 2 logs from auth_service
        for log in logs:
            assert log.facility == "auth_service"

    def test_get_logs_by_event_name(self, db_session):
        """Test getting logs filtered by event name"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = LogFilter(event_name="user_login")
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 1  # Should get 1 log with user_login event
        assert logs[0].event_name == "user_login"

    def test_get_logs_multiple_filters(self, db_session):
        """Test getting logs with multiple filters applied"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = LogFilter(
            facility="auth_service",
            level=Level.INFO,
            status=Status.SUCCESS
        )
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 1  # Should get 1 log matching all criteria
        log = logs[0]
        assert log.facility == "auth_service"
        assert log.level == Level.INFO.value
        assert log.status == Status.SUCCESS.value

    def test_get_logs_empty_result(self, db_session):
        """Test getting logs with filters that return no results"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = LogFilter(facility="non_existent_service")
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 0

    def test_get_logs_date_range_no_results(self, db_session):
        """Test getting logs with date range that has no logs"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        future_start = datetime.now() + timedelta(hours=1)
        future_end = datetime.now() + timedelta(hours=2)
        
        # Act
        log_filter = LogFilter(
            start_date=future_start,
            end_date=future_end
        )
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 0

    def test_get_logs_all_levels_filtered(self, db_session):
        """Test getting logs for each level individually"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        levels = [Level.DEBUG, Level.INFO, Level.WARNING, Level.ERROR, Level.CRITICAL]
        
        for level in levels:
            # Act
            log_filter = LogFilter(level=level)
            logs, _ = logs_repo.get(log_filter, db_session)
            
            # Assert
            for log in logs:
                assert log.level == level.value

    def test_get_logs_all_statuses_filtered(self, db_session):
        """Test getting logs for each status individually"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        statuses = [Status.SUCCESS, Status.FAILURE]
        
        for status in statuses:
            # Act
            log_filter = LogFilter(status=status)
            logs, _ = logs_repo.get(log_filter, db_session)
            
            # Assert
            for log in logs:
                assert log.status == status.value

    def test_get_logs_complex_filter_combination(self, db_session):
        """Test getting logs with complex filter combination"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        start_date = datetime.now() - timedelta(hours=4)
        end_date = datetime.now()
        
        # Act
        log_filter = LogFilter(
            start_date=start_date,
            end_date=end_date,
            level=Level.ERROR,
            status=Status.FAILURE,
            facility="auth_service",
            page=1,
            limit=10
        )
        logs, total_items = logs_repo.get(log_filter, db_session)
        
        # Assert
        assert total_items == 1  # Should get 1 log matching all criteria
        log = logs[0]
        assert log.timestamp >= start_date
        assert log.timestamp <= end_date
        assert log.level == Level.ERROR.value
        assert log.status == Status.FAILURE.value
        assert log.facility == "auth_service"

class TestGetLogByIdRepo:

    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import LogSchema
        db_session.query(LogSchema).delete()
        db_session.flush()

    def test_get_log_by_id_success(self, db_session):
        """Test getting a log by id"""
        # Arrange
        self._clean_database(db_session)
        log_create = LogCreate(
            timestamp=datetime.now(),
            facility="auth_service",
            event_name="user_login",
            level=Level.INFO,
            message="User logged in successfully",
            status=Status.SUCCESS,
            details={"user_id": 123, "ip": "192.168.1.1"},
            result={"success": True}
        )

        result = logs_repo.create(log_create, db_session)
        log_id = result.id
        
        # Act
        log = logs_repo.get_by_id(log_id, db_session)
        
        # Assert
        assert log is not None
        assert log.id == log_id
        assert log.facility == "auth_service"
        assert log.event_name == "user_login"
        assert log.level == Level.INFO.value
        assert log.status == Status.SUCCESS.value
        assert log.details == {"user_id": 123, "ip": "192.168.1.1"}
        assert log.result == {"success": True}

    def test_get_log_by_id_not_found(self, db_session):
        """Test getting a log by id that does not exist"""
        # Arrange
        self._clean_database(db_session)
        log_id = 1
        
        # Act
        log = logs_repo.get_by_id(log_id, db_session)
        
        # Assert
        assert log is None