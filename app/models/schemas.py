from pydantic import BaseModel, Field
from typing import Any


# ─── Request Models ────────────────────────────────────────────

class AppendRowRequest(BaseModel):
    """Request body for appending a new row to a sheet."""
    values: list[str] = Field(
        ...,
        description="List of cell values for the new row (left to right).",
        examples=[["Alice", "30", "Engineer", "alice@example.com"]],
    )


class UpdateRowRequest(BaseModel):
    """Request body for updating an existing row."""
    values: list[str] = Field(
        ...,
        description="New list of cell values to replace the existing row.",
        examples=[["Alice Updated", "31", "Senior Engineer", "alice@example.com"]],
    )


# ─── Response Models ───────────────────────────────────────────

class RowItem(BaseModel):
    """A single row represented as a dict (header → value)."""
    data: dict[str, Any] = Field(..., description="Row data keyed by column header.")


class SheetResponse(BaseModel):
    """Generic success response wrapper."""
    success: bool = True
    message: str = ""
    data: Any = None


class RowsResponse(BaseModel):
    """Response containing multiple rows."""
    success: bool = True
    sheet_name: str
    total_rows: int
    rows: list[dict[str, Any]]


class RangeResponse(BaseModel):
    """Response for a raw range read."""
    success: bool = True
    sheet_name: str
    range_: str
    values: list[list[str]]


class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = False
    detail: str
