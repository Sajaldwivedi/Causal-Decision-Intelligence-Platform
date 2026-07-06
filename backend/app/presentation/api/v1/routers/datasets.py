"""Dataset ingestion and lifecycle endpoints."""

from __future__ import annotations

from http import HTTPStatus
from uuid import UUID

from fastapi import APIRouter, File, Form, Query, UploadFile

from app.presentation.api.deps import (
    DeleteDatasetDep,
    GetDatasetDep,
    GetDatasetPreviewDep,
    ListDatasetVersionsDep,
    ListDatasetsDep,
    TenantContextDep,
    UploadDatasetDep,
    UploadDatasetVersionDep,
)
from app.presentation.api.schemas.common import DataResponse
from app.presentation.api.schemas.dataset import (
    DatasetPreviewResponse,
    DatasetResponse,
    DatasetVersionResponse,
    UploadResultResponse,
)

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.post(
    "/upload",
    response_model=DataResponse[UploadResultResponse],
    status_code=HTTPStatus.CREATED,
    summary="Upload a new dataset to a project",
)
async def upload_dataset(
    tenant: TenantContextDep,
    use_case: UploadDatasetDep,
    project_id: UUID = Form(...),
    file: UploadFile = File(...),
    name: str | None = Form(default=None),
    description: str | None = Form(default=None),
) -> DataResponse[UploadResultResponse]:
    data = await file.read()
    result = await use_case.execute(
        tenant=tenant,
        project_id=project_id,
        filename=file.filename or "upload.csv",
        content_type=file.content_type,
        data=data,
        name=name,
        description=description,
    )
    return DataResponse(data=UploadResultResponse.from_dto(result))


@router.get(
    "",
    response_model=DataResponse[list[DatasetResponse]],
    summary="List datasets in a project",
)
async def list_datasets(
    tenant: TenantContextDep,
    use_case: ListDatasetsDep,
    project_id: UUID = Query(..., description="Project to list datasets from"),
) -> DataResponse[list[DatasetResponse]]:
    rows = await use_case.execute(tenant=tenant, project_id=project_id)
    return DataResponse(data=[DatasetResponse.from_dto(row) for row in rows])


@router.get(
    "/{dataset_id}",
    response_model=DataResponse[DatasetResponse],
    summary="Get dataset details",
)
async def get_dataset(
    dataset_id: UUID,
    tenant: TenantContextDep,
    use_case: GetDatasetDep,
) -> DataResponse[DatasetResponse]:
    dataset = await use_case.execute(tenant=tenant, dataset_id=dataset_id)
    return DataResponse(data=DatasetResponse.from_dto(dataset))


@router.get(
    "/{dataset_id}/versions",
    response_model=DataResponse[list[DatasetVersionResponse]],
    summary="List all versions of a dataset",
)
async def list_dataset_versions(
    dataset_id: UUID,
    tenant: TenantContextDep,
    use_case: ListDatasetVersionsDep,
) -> DataResponse[list[DatasetVersionResponse]]:
    rows = await use_case.execute(tenant=tenant, dataset_id=dataset_id)
    return DataResponse(data=[DatasetVersionResponse.from_dto(row) for row in rows])


@router.get(
    "/{dataset_id}/preview",
    response_model=DataResponse[DatasetPreviewResponse],
    summary="Preview dataset rows and schema",
)
async def preview_dataset(
    dataset_id: UUID,
    tenant: TenantContextDep,
    use_case: GetDatasetPreviewDep,
    version_id: UUID | None = Query(default=None),
) -> DataResponse[DatasetPreviewResponse]:
    preview = await use_case.execute(
        tenant=tenant, dataset_id=dataset_id, version_id=version_id
    )
    return DataResponse(data=DatasetPreviewResponse.from_dto(preview))


@router.delete(
    "/{dataset_id}",
    status_code=HTTPStatus.NO_CONTENT,
    summary="Soft-delete a dataset",
)
async def delete_dataset(
    dataset_id: UUID,
    tenant: TenantContextDep,
    use_case: DeleteDatasetDep,
) -> None:
    await use_case.execute(tenant=tenant, dataset_id=dataset_id)


@router.post(
    "/{dataset_id}/new-version",
    response_model=DataResponse[UploadResultResponse],
    status_code=HTTPStatus.CREATED,
    summary="Upload a new version of an existing dataset",
)
async def upload_new_version(
    dataset_id: UUID,
    tenant: TenantContextDep,
    use_case: UploadDatasetVersionDep,
    file: UploadFile = File(...),
) -> DataResponse[UploadResultResponse]:
    data = await file.read()
    result = await use_case.execute(
        tenant=tenant,
        dataset_id=dataset_id,
        filename=file.filename or "upload.csv",
        content_type=file.content_type,
        data=data,
    )
    return DataResponse(data=UploadResultResponse.from_dto(result))
