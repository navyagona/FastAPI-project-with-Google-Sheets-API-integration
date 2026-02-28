import os
from typing import Any
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from fastapi import HTTPException


SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


class SheetsService:
    """
    Service class encapsulating all Google Sheets API v4 operations.

    Usage:
        service = SheetsService(credentials_file="credentials/service_account.json",
                                spreadsheet_id="your_spreadsheet_id")
        rows = service.get_all_rows("Sheet1")
    """

    def __init__(self, credentials_file: str, spreadsheet_id: str):
        if not os.path.exists(credentials_file):
            raise FileNotFoundError(
                f"Google credentials file not found: '{credentials_file}'. "
                "Please follow the README to set up a service account and provide the JSON key."
            )
        if not spreadsheet_id:
            raise ValueError(
                "SPREADSHEET_ID is not set. Please add it to your .env file."
            )

        self.spreadsheet_id = spreadsheet_id
        creds = service_account.Credentials.from_service_account_file(
            credentials_file, scopes=SCOPES
        )
        self._service = build("sheets", "v4", credentials=creds, cache_discovery=False)
        self._sheet = self._service.spreadsheets()

    # ─── Internal Helpers ───────────────────────────────────────

    def _handle_http_error(self, error: HttpError, context: str) -> None:
        """Convert Google API HttpError into a FastAPI HTTPException."""
        raise HTTPException(
            status_code=error.resp.status,
            detail=f"Google Sheets API error during {context}: {error._get_reason()}",
        )

    # ─── Public Methods ─────────────────────────────────────────

    def read_range(self, sheet_name: str, range_: str) -> list[list[str]]:
        """
        Read a raw A1-notation range from the given sheet.
        Returns a list of rows, where each row is a list of cell strings.
        """
        full_range = f"{sheet_name}!{range_}"
        try:
            result = (
                self._sheet.values()
                .get(spreadsheetId=self.spreadsheet_id, range=full_range)
                .execute()
            )
            return result.get("values", [])
        except HttpError as e:
            self._handle_http_error(e, f"read_range({full_range})")

    def get_all_rows(self, sheet_name: str) -> list[dict[str, Any]]:
        """
        Read all rows from a sheet tab.
        The first row is treated as the header and used as dict keys.
        Returns a list of dicts where each dict represents one data row.
        """
        all_values = self.read_range(sheet_name, "A:ZZ")
        if not all_values:
            return []

        headers = all_values[0]
        rows = []
        for row in all_values[1:]:
            # Pad shorter rows with empty strings
            padded = row + [""] * (len(headers) - len(row))
            rows.append(dict(zip(headers, padded)))
        return rows

    def append_row(self, sheet_name: str, values: list[str]) -> dict:
        """
        Append a new row of values to the end of the given sheet.
        Returns the API update result metadata.
        """
        range_ = f"{sheet_name}!A1"
        body = {"values": [values]}
        try:
            result = (
                self._sheet.values()
                .append(
                    spreadsheetId=self.spreadsheet_id,
                    range=range_,
                    valueInputOption="USER_ENTERED",
                    insertDataOption="INSERT_ROWS",
                    body=body,
                )
                .execute()
            )
            return result.get("updates", {})
        except HttpError as e:
            self._handle_http_error(e, "append_row")

    def update_row(self, sheet_name: str, row_index: int, values: list[str]) -> dict:
        """
        Update an existing row by 1-indexed row number (row 1 = header, row 2 = first data row).
        Returns the API update result metadata.
        """
        range_ = f"{sheet_name}!A{row_index}"
        body = {"values": [values]}
        try:
            result = (
                self._sheet.values()
                .update(
                    spreadsheetId=self.spreadsheet_id,
                    range=range_,
                    valueInputOption="USER_ENTERED",
                    body=body,
                )
                .execute()
            )
            return result
        except HttpError as e:
            self._handle_http_error(e, f"update_row(row={row_index})")

    def delete_row(self, sheet_name: str, row_index: int) -> dict:
        """
        Delete a row by 1-indexed row number using a batchUpdate deleteDimension request.
        Row indices are converted to 0-based for the API.
        """
        # First we need the sheet (tab) ID
        try:
            spreadsheet = self._sheet.get(spreadsheetId=self.spreadsheet_id).execute()
        except HttpError as e:
            self._handle_http_error(e, "get spreadsheet metadata")

        sheet_id = None
        for sheet in spreadsheet.get("sheets", []):
            if sheet["properties"]["title"] == sheet_name:
                sheet_id = sheet["properties"]["sheetId"]
                break

        if sheet_id is None:
            raise HTTPException(
                status_code=404,
                detail=f"Sheet tab '{sheet_name}' not found in the spreadsheet.",
            )

        # API uses 0-based index; our row_index is 1-based
        start_index = row_index - 1
        body = {
            "requests": [
                {
                    "deleteDimension": {
                        "range": {
                            "sheetId": sheet_id,
                            "dimension": "ROWS",
                            "startIndex": start_index,
                            "endIndex": start_index + 1,
                        }
                    }
                }
            ]
        }
        try:
            result = (
                self._sheet.batchUpdate(
                    spreadsheetId=self.spreadsheet_id, body=body
                ).execute()
            )
            return result
        except HttpError as e:
            self._handle_http_error(e, f"delete_row(row={row_index})")

    def get_sheet_names(self) -> list[str]:
        """Return a list of all sheet tab names in the spreadsheet."""
        try:
            spreadsheet = self._sheet.get(spreadsheetId=self.spreadsheet_id).execute()
            return [
                sheet["properties"]["title"]
                for sheet in spreadsheet.get("sheets", [])
            ]
        except HttpError as e:
            self._handle_http_error(e, "get_sheet_names")
