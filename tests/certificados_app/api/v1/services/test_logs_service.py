import pytest
from datetime import datetime, timedelta

from certificados_app.api.v1.services import logs_service
from certificados_app.api.v1.models import (
    dto_logs,
    dto_responses,
)
from certificados_app.core.enum import Level, Status
from certificados_app.api.v1.services.exceptions import NotFoundException



class TestCreateLogService:
    """
    Test the create log service.
    The service should return a dto_logs.LogResponse object with the correct fields.
    """
    def test_if_returns_correct_response(self, db_session):
        log_create = dto_logs.LogCreate(
            timestamp=datetime.now(),
            facility="test_facility",
            event_name="test_event",
            level=Level.INFO,
            message="Test log message",
            status=Status.SUCCESS,
            details={"key": "value"},
            result={"success": True}
        )

        response = logs_service.create_log(
            log_create,
            db_session
        )

        assert isinstance(response, dto_logs.LogResponse)
        assert response.id == 1
        assert response.timestamp == log_create.timestamp
        assert response.facility == log_create.facility
        assert response.event_name == log_create.event_name
        assert response.level == log_create.level
        assert response.message == log_create.message
        assert response.status == log_create.status
        assert response.details == log_create.details
        assert response.result == log_create.result

class TestGetLogsService:
    """
    Test the get logs service.
    The service should return a paginated response with the correct fields.
    """
    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import LogSchema
        db_session.query(LogSchema).delete()
        db_session.flush()

    def _create_test_logs(self, db_session):
        """Helper method to create test logs with different properties"""
        test_logs = [
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(hours=3),
                facility="auth_service",
                event_name="user_login",
                level=Level.INFO,
                message="User logged in successfully",
                status=Status.SUCCESS,
                details={"user_id": 123, "ip": "192.168.1.1"}
            ),
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(hours=2),
                facility="payment_service",
                event_name="payment_processed",
                level=Level.INFO,
                message="Payment processed successfully",
                status=Status.SUCCESS,
                details={"amount": 100.0, "currency": "USD"}
            ),
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(hours=1),
                facility="auth_service",
                event_name="login_failed",
                level=Level.ERROR,
                message="Invalid credentials provided",
                status=Status.FAILURE,
                details={"attempts": 3, "ip": "192.168.1.2"}
            ),
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(minutes=30),
                facility="notification_service",
                event_name="email_sent",
                level=Level.DEBUG,
                message="Email notification sent",
                status=Status.SUCCESS,
                details={"recipient": "user@example.com"}
            ),
            dto_logs.LogCreate(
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
            result = logs_service.create_log(log_data, db_session)
            created_logs.append(result)
        
        return created_logs

    def test_get_all_logs_no_filter(self, db_session):
        """Test getting all logs without any filter"""
        # Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
        
        # Act
        log_filter = dto_logs.LogFilter()
        response = logs_service.get_logs(log_filter, db_session)

        
        
        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)

        # meta tests
        meta = response.meta

        assert meta.page == 1
        assert meta.per_page == 10
        assert meta.total_items == 5
        assert meta.total_pages == 1
        assert meta.has_next == False
        assert meta.has_previous == False

        # data tests
        data = response.data

        assert isinstance(data[0], dto_logs.LogResponse)
        assert data[0].id == 1
        assert data[0].facility == "auth_service"
        assert data[0].event_name == "user_login"
        assert data[0].level == Level.INFO.value
        assert data[0].message == "User logged in successfully"
        assert data[0].status == Status.SUCCESS.value
        assert data[0].details == {"user_id": 123, "ip": "192.168.1.1"}
        assert data[0].result == None

        assert data[1].id == 2
        assert data[1].facility == "payment_service"
        assert data[1].event_name == "payment_processed"
        assert data[1].level == Level.INFO.value
        assert data[1].message == "Payment processed successfully"
        assert data[1].status == Status.SUCCESS.value
        assert data[1].details == {"amount": 100.0, "currency": "USD"}
        assert data[1].result == None

        assert data[2].id == 3
        assert data[2].facility == "auth_service"
        assert data[2].event_name == "login_failed"
        assert data[2].level == Level.ERROR.value
        assert data[2].message == "Invalid credentials provided"
        assert data[2].status == Status.FAILURE.value
        assert data[2].details == {"attempts": 3, "ip": "192.168.1.2"}
        assert data[2].result == None

        assert data[3].id == 4
        assert data[3].facility == "notification_service"
        assert data[3].event_name == "email_sent"
        assert data[3].level == Level.DEBUG.value
        assert data[3].message == "Email notification sent"
        assert data[3].status == Status.SUCCESS.value
        assert data[3].details == {"recipient": "user@example.com"}
        assert data[3].result == None

        assert data[4].id == 5
        assert data[4].facility == "database_service"
        assert data[4].event_name == "connection_lost"
        assert data[4].level == Level.CRITICAL.value
        assert data[4].message == "Database connection lost"
        assert data[4].status == Status.FAILURE.value
        assert data[4].details == {"retry_count": 5}
        assert data[4].result == None

        

    def test_get_all_logs_no_filter_with_pagination(self, db_session):
        
        ## Arrange
        self._clean_database(db_session)
        
        # creating 15 logs
        for i in range(2):
            print(f"Creating log {i+1}")
            self._create_test_logs(db_session)

        # Act
        log_filter = dto_logs.LogFilter(
            page=2,
            limit=3,
        )
        response = logs_service.get_logs(log_filter, db_session)
        
        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)

        # meta tests
        meta = response.meta

        assert meta.page == 2
        assert meta.per_page == 3
        assert meta.total_items == 10
        assert meta.total_pages == 4
        assert meta.has_next == True
        assert meta.has_previous == True

    def test_get_all_logs_with_level_filter_with_pagination_and_filter(self, db_session):
        ## Arrange
        self._clean_database(db_session)
        
        # creating 15 logs
        for i in range(2):
            print(f"Creating log {i+1}")
            self._create_test_logs(db_session)
            
        # Act
        log_filter = dto_logs.LogFilter(
            page=1,
            limit=3,
            level=Level.INFO,
        )
        response = logs_service.get_logs(log_filter, db_session)

        assert isinstance(response, dto_responses.PaginatedResponse)
        assert isinstance(response.meta, dto_responses.PageMeta)

        # meta tests
        meta = response.meta

        assert meta.page == 1
        
        assert meta.per_page == 3
        assert meta.total_items == 4
        assert meta.total_pages == 2
        assert meta.has_next == True
        assert meta.has_previous == False

        # data tests
        for log in response.data:
            assert isinstance(log, dto_logs.LogResponse)
            assert log.level == Level.INFO.value

    def test_get_all_logs_with_start_date_range_filter(self, db_session):
        ## Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
            
        # Act
        log_filter = dto_logs.LogFilter(
            page=1,
            limit=3,
            start_date=datetime.now() - timedelta(days=100000),
        )
        response = logs_service.get_logs(log_filter, db_session)

        assert response.meta.total_items == 5
        assert response.meta.total_pages == 2
        assert response.meta.has_next == True
        assert response.meta.has_previous == False
        assert len(response.data) == 3

    def test_get_all_logs_with_end_date_range_filter(self, db_session):
        ## Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
            
        # Act
        log_filter = dto_logs.LogFilter(
            page=1,
            limit=3,
            end_date=datetime.now(),
        )
        response = logs_service.get_logs(log_filter, db_session)

        assert response.meta.total_items == 5
        assert response.meta.total_pages == 2
        assert response.meta.has_next == True
        assert response.meta.has_previous == False
        assert len(response.data) == 3
        
    def test_get_all_logs_with_start_date_range_filter_and_end_date_range_filter(self, db_session):
        ## Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)
            
        # Act
        log_filter = dto_logs.LogFilter(
            page=1,
            limit=3,
            start_date=datetime.now() - timedelta(hours=1),
            end_date=datetime.now(),
        )
        response = logs_service.get_logs(log_filter, db_session)

        assert response.meta.total_items == 2
        assert response.meta.total_pages == 1
        assert response.meta.has_next == False
        assert response.meta.has_previous == False
        assert len(response.data) == 2

class TestGetLogByIdService:

    def _clean_database(self, db_session):
        """Helper method to clean the database before each test"""
        from certificados_app.db.schemas import LogSchema
        db_session.query(LogSchema).delete()
        db_session.flush()

    def _create_test_logs(self, db_session):
        """Helper method to create test logs with different properties"""
        test_logs = [
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(hours=3),
                facility="auth_service",
                event_name="user_login",
                level=Level.INFO,
                message="User logged in successfully",
                status=Status.SUCCESS,
                details={"user_id": 123, "ip": "192.168.1.1"}
            ),
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(hours=2),
                facility="payment_service",
                event_name="payment_processed",
                level=Level.INFO,
                message="Payment processed successfully",
                status=Status.SUCCESS,
                details={"amount": 100.0, "currency": "USD"}
            ),
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(hours=1),
                facility="auth_service",
                event_name="login_failed",
                level=Level.ERROR,
                message="Invalid credentials provided",
                status=Status.FAILURE,
                details={"attempts": 3, "ip": "192.168.1.2"}
            ),
            dto_logs.LogCreate(
                timestamp=datetime.now() - timedelta(minutes=30),
                facility="notification_service",
                event_name="email_sent",
                level=Level.DEBUG,
                message="Email notification sent",
                status=Status.SUCCESS,
                details={"recipient": "user@example.com"}
            ),
            dto_logs.LogCreate(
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
            result = logs_service.create_log(log_data, db_session)
            created_logs.append(result)
        
        return created_logs
    
    def test_get_log_by_id_success(self, db_session):
        ## Arrange
        self._clean_database(db_session)
        self._create_test_logs(db_session)

        response = logs_service.get_log_by_id(1, db_session)

        assert response.id == 1
        assert response.facility == "auth_service"
        assert response.event_name == "user_login"
        assert response.level == Level.INFO.value
        assert response.message == "User logged in successfully"
        assert response.status == Status.SUCCESS.value
        assert response.details == {"user_id": 123, "ip": "192.168.1.1"}
        assert response.result == None

    def test_get_log_by_id_not_found(self, db_session):
        ## Arrange
        self._clean_database(db_session)

        # Act
        with pytest.raises(NotFoundException) as e:
            logs_service.get_log_by_id(100, db_session)

        assert e.value.resource == "id"
        assert e.value.identifier == "100"
        assert str(e.value) == "id not found: 100"

