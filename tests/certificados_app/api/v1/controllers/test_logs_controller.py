from _pytest import monkeypatch
import pytest
from unittest.mock import MagicMock
from unittest.mock import patch
from fastapi import FastAPI
from fastapi.testclient import TestClient

from certificados_app.api.v1.models import dto_logs
from certificados_app.core.enum import Level, Status
from datetime import datetime

from certificados_app.api.v1.controllers.logs_controller import router
from certificados_app.api.v1.services import logs_service

from certificados_app.api.v1.models import dto_responses
from certificados_app.api.main import create_app

app = create_app()
client = TestClient(app)

class TestCreateLogController:
    """
    Test the create log controller.
    The controller should return a dto_logs.LogResponse object with the correct fields.
    """
    def test_create_log_success(self):
        """Test creating a log successfully"""
        # Arrange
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

        # Act
        response = client.post("api/v1/logs/", json=log_create.model_dump(mode="json"))
        
        assert response.status_code == 201
        
        data = response.json()
        assert data["id"] is not None
        assert data["timestamp"] is not None
        assert data["facility"] == log_create.facility
        assert data["event_name"] == log_create.event_name
        assert data["level"] == log_create.level
        assert data["message"] == log_create.message
        assert data["status"] == log_create.status
        assert data["details"] == log_create.details
        
    def test_create_log_invalid_data(self):
        """Test creating a log with invalid data"""
        # Arrange
        log_create = dto_logs.LogCreate(
            timestamp=datetime.now(),
            facility="test_facility",
            event_name="test_event",
            level=Level.INFO,
            message="Test log message",
            status=Status.SUCCESS,
        )
        # Act
        response = client.post("api/v1/logs/", json="invalid_data")
        assert response.status_code == 422
        
    
class TestGetLogsByIDController:
    """
    Test the get logs by id controller.
    The controller should return a dto_logs.LogResponse object with the correct fields.
    """
    def test_get_logs_by_id_success(
        self, 
        monkeypatch
    ):

        expected_response = dto_logs.LogResponse(
            id=1,
            timestamp=datetime.now(),
            facility="test_facility",
            event_name="test_event",
            level=Level.INFO,
            message="Test log message",
            status=Status.SUCCESS,
            details={"key": "value"},
            result={"success": True}
        )

        def fake_get_log_by_id(log_id: int, session):
            assert log_id == expected_response.id
            return expected_response
        
        monkeypatch.setattr(logs_service, "get_log_by_id", fake_get_log_by_id)
        
        # Act
        response = client.get(f"api/v1/logs/{expected_response.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == expected_response.id
        assert data["timestamp"] == expected_response.timestamp.isoformat()
        assert data["facility"] == expected_response.facility
        assert data["event_name"] == expected_response.event_name
        assert data["level"] == expected_response.level
        assert data["message"] == expected_response.message
        assert data["status"] == expected_response.status
        assert data["details"] == expected_response.details
        assert data["result"] == expected_response.result

    def test_get_logs_by_id_not_found(
        self, 
    ):
        """Test getting a log by id that does not exist"""
        log_id = 10000

        response = client.get(f"api/v1/logs/{log_id}")

        assert response.status_code == 404
        
        assert response.json()["status_code"] == 404
        assert response.json()["error"] == "Not Found"
        assert "log" in response.json()["message"]
        assert "id not found: 10000" in response.json()["message"]
        assert "/api/v1/logs/10000" in response.json()["path"]

class TestGetLogsController:
    
    def test_get_logs_without_query_parameters(
        self,
        monkeypatch
    ):
        expected_response = dto_responses.PaginatedResponse(
            data=[],
            meta=dto_responses.PageMeta(
                page=1,
                per_page=3,
                total_items=0,
                total_pages=0,
                has_next=False,
                has_previous=False
            )
        )

        def fake_get_logs(log_filter: dto_logs.LogFilter, session):
            return expected_response

        monkeypatch.setattr(logs_service, "get_logs", fake_get_logs)

        response = client.get("api/v1/logs")

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")

    def test_get_logs_with_correct_date_query_parameters(
        self,
        monkeypatch
    ):
        expected_response = dto_responses.PaginatedResponse(
            data=[],
            meta=dto_responses.PageMeta(
                page=1,
                per_page=3,
                total_items=0,
                total_pages=0,
                has_next=False,
                has_previous=False
            )
        )

        def fake_get_logs(log_filter: dto_logs.LogFilter, session):
            return expected_response

        monkeypatch.setattr(logs_service, "get_logs", fake_get_logs)

        response = client.get(
            "api/v1/logs", 
            params={
                "start_date": "2025-10-29T15:09:09.076Z",
                "end_date": "2025-10-29T15:09:09.076Z"
            }
        )

        assert response.status_code == 200
        assert response.json() == expected_response.model_dump(mode="json")

    def test_get_logs_with_incorrect_date_query_parameters(
            self,
            monkeypatch
        ):
            expected_response = dto_responses.PaginatedResponse(
                data=[],
                meta=dto_responses.PageMeta(
                    page=1,
                    per_page=3,
                    total_items=0,
                    total_pages=0,
                    has_next=False,
                    has_previous=False
                )
            )

            def fake_get_logs(log_filter: dto_logs.LogFilter, session):
                return expected_response

            monkeypatch.setattr(logs_service, "get_logs", fake_get_logs)

            response = client.get(
                "api/v1/logs", 
                params={
                    "start_date": "2025-10-29T15:09.076Z",
                    "end_date": "2025-10-29T15:09:09.076Z"
                }
            )

            assert response.status_code == 422
            
        



