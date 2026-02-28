from fastapi import APIRouter, Depends, Path, HTTPException
from app.services.sheets_service import SheetsService
from app.core.dependencies import get_sheets_service
from app.models.schemas import (
    AppendRowRequest,
    UpdateRowRequest,
    SheetResponse,
    RowsResponse,
    RangeResponse,
    ErrorResponse,
)

router = APIRouter(prefix="/sheets", tags=["Google Sheets"])


# ─── GET all sheet tab names ────────────────────────────────────

@router.get(
    "/tabs",
    response_model=SheetResponse,
    summary="List Sheet Tabs",
    description="Returns the names of all tabs (sheets) in the configured spreadsheet.",
)
async def list_tabs(service: SheetsService = Depends(get_sheets_service)):
    names = service.get_sheet_names()
    return SheetResponse(
        message=f"Found {len(names)} sheet tab(s).",
        data=names,
    )


# ─── GET all rows ───────────────────────────────────────────────

@router.get(
    "/{sheet_name}/rows",
    response_model=RowsResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Get All Rows",
    description=(
        "Reads all rows from the given sheet tab. "
        "The **first row** is treated as a header and used as column names in the response."
    ),
)
async def get_all_rows(
    sheet_name: str = Path(..., description="The name of the sheet tab, e.g. 'Sheet1'"),
    service: SheetsService = Depends(get_sheets_service),
):
    rows = service.get_all_rows(sheet_name)
    return RowsResponse(
        sheet_name=sheet_name,
        total_rows=len(rows),
        rows=rows,
    )


# ─── GET a raw A1-notation range ────────────────────────────────

@router.get(
    "/{sheet_name}/range/{range_}",
    response_model=RangeResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Read Range",
    description=(
        "Read raw cell values from an A1-notation range, e.g. `A1:C10` or `A:D`. "
        "Returns a 2D list of strings."
    ),
)
async def read_range(
    sheet_name: str = Path(..., description="Sheet tab name"),
    range_: str = Path(..., description="A1-notation range, e.g. 'A1:C10'"),
    service: SheetsService = Depends(get_sheets_service),
):
    values = service.read_range(sheet_name, range_)
    return RangeResponse(
        sheet_name=sheet_name,
        range_=range_,
        values=values,
    )


# ─── POST append a new row ─────────────────────────────────────

@router.post(
    "/{sheet_name}/rows",
    response_model=SheetResponse,
    status_code=201,
    responses={400: {"model": ErrorResponse}},
    summary="Append Row",
    description="Appends a new row of values to the end of the specified sheet tab.",
)
async def append_row(
    body: AppendRowRequest,
    sheet_name: str = Path(..., description="Sheet tab name"),
    service: SheetsService = Depends(get_sheets_service),
):
    result = service.append_row(sheet_name, body.values)
    return SheetResponse(
        message=f"Row appended successfully to '{sheet_name}'.",
        data=result,
    )


# ─── PUT update an existing row ────────────────────────────────

@router.put(
    "/{sheet_name}/rows/{row_index}",
    response_model=SheetResponse,
    responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
    summary="Update Row",
    description=(
        "Updates a row at the given **1-indexed** row number. "
        "Row 1 is the header; row 2 is the first data row."
    ),
)
async def update_row(
    body: UpdateRowRequest,
    sheet_name: str = Path(..., description="Sheet tab name"),
    row_index: int = Path(..., ge=1, description="1-indexed row number to update (row 1 = header)"),
    service: SheetsService = Depends(get_sheets_service),
):
    result = service.update_row(sheet_name, row_index, body.values)
    return SheetResponse(
        message=f"Row {row_index} in '{sheet_name}' updated successfully.",
        data=result,
    )


# ─── DELETE a row ──────────────────────────────────────────────

@router.delete(
    "/{sheet_name}/rows/{row_index}",
    response_model=SheetResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Delete Row",
    description=(
        "Deletes the row at the given **1-indexed** row number. "
        "Rows below the deleted one shift up automatically."
    ),
)
async def delete_row(
    sheet_name: str = Path(..., description="Sheet tab name"),
    row_index: int = Path(..., ge=1, description="1-indexed row number to delete"),
    service: SheetsService = Depends(get_sheets_service),
):
    service.delete_row(sheet_name, row_index)
    return SheetResponse(
        message=f"Row {row_index} in '{sheet_name}' deleted successfully.",
    )
