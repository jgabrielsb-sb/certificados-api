from fastapi.testclient import TestClient

from certificados_app.api.main import create_app
from certificados_app.api.v1.models import dto_supplier

app = create_app()
client = TestClient(app)

class TestCreateSupplierController:

    def test_create_supplier_sucess(self):
        supplier_create = dto_supplier.SupplierCreate(
            cnpj="12345678912"
        )

        response = client.post(
            "api/v1/suppliers/", 
            json=supplier_create.model_dump(mode="json")
        )

        assert response.status_code == 201
