from certificados_app.api.v1.models import (
    dto_document,
    dto_responses
)

from certificados_app.api.v1.services import (
    document_type_service,
    supplier_service,
)

from certificados_app.api.v1.repos import (
    document_repo
)

from certificados_app.core.config import settings

from certificados_app.api.v1.services.exceptions import *

from sqlalchemy.orm import Session
import base64
from pathlib import Path    
import os


def create_document(
    document_create: dto_document.DocumentCreate,
    session: Session,
    pdf_files_dir: str = settings.PDF_FILES_DIR,
) -> dto_document.DocumentResponse:
    # check if the supplier id exists; 
    # will raise NotFoundException if not
    supplier_id = document_create.supplier_id
    supplier = supplier_service.get_supplier_by_id(supplier_id, session)

    # check if the document type exists;
    # will raise NotFoundException if not
    document_type_id = document_create.document_type_id
    document_type = document_type_service.get_document_type_by_id(document_type_id, session)

    # check if the document already exists
    document_db = document_repo.get_by_identifier(document_create.identifier, session)
    if document_db:
        raise ConflictException(
            resource="identifier",
            identifier=document_create.identifier,
            object="document"
        )

    # check if the file is a valid PDF
    import base64
    pdf_bytes = base64.b64decode(document_create.base64_pdf)
    if not pdf_bytes.startswith(b"%PDF-"):
        raise InvalidFileException(
            message="The document file must be a PDF",
        )

    # get the file name
    file_name = f"{supplier.cnpj}_{document_type.name.replace(' ', '_')}_{document_create.identifier}.pdf"

    # save the file
    file_path = Path(pdf_files_dir).joinpath(file_name)
    file_path.parent.mkdir(parents=True, exist_ok=True)  # Creates all parent dirs if needed
    Path(file_path).touch()  # Now this will work
    with open(file_path, "wb") as f:
        f.write(pdf_bytes)


    # create the document
    document_create_repo = dto_document.DocumentCreateRepo(
        **document_create.model_dump(),
        pdf_path=str(file_path)
    )
    document_db = document_repo.create(
        document_create_repo, 
        session
    )
    document_dto = dto_document.DocumentResponse(
        **document_db.__dict__,
        base64_pdf=document_create.base64_pdf,
    )
    session.commit()
    return document_dto

def get_documents(
    document_filter: dto_document.DocumentFilter,
    session: Session,
) -> dto_responses.PaginatedResponse[dto_document.DocumentResponse]:
   
    documents_db, total_items = document_repo.get(
        document_filter,
        session
    )

    documents_dto = []

    for document_db in documents_db:
        with open(document_db.pdf_path, "rb") as f:
            pdf_bytes = f.read()

        base64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
        documents_dto.append(dto_document.DocumentResponse(
            **document_db.__dict__,
            base64_pdf=base64_pdf
        ))

    total_pages = max(1, (total_items + document_filter.limit - 1) // document_filter.limit)
    meta = dto_responses.PageMeta(
        page=document_filter.page,
        per_page=document_filter.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=document_filter.page < total_pages,
        has_previous=document_filter.page > 1,
    )

    return dto_responses.PaginatedResponse(
        data=documents_dto, 
        meta=meta
    )

def get_document_by_id(
    document_id: int,
    session: Session,
):
    document_db = document_repo.get_by_id(document_id, session)

    if not document_db:
        raise NotFoundException(
            resource="id",
            identifier=document_id,
            object="document"
        )

    with open(document_db.pdf_path, "rb") as f:
        pdf_bytes = f.read()

    document_dto = dto_document.DocumentResponse(
        **document_db.__dict__,
        base64_pdf=pdf_bytes
    )

    return document_dto

