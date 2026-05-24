from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from google.get_creds import get_creds
from settings.config import sheet_id


def get_sheet_id(write_sheet_id, service, sheet_name):
    metadata = service.spreadsheets().get(spreadsheetId=write_sheet_id).execute()
    for sheet in metadata["sheets"]:
        if sheet["properties"]["title"] == sheet_name:
            return sheet["properties"]["sheetId"]
    raise Exception(f"Sheet '{sheet_name}' not found.")


def update_values(
    range_name, values, write_sheet_id=None, shift_old=True, user_entered=False, use_service_account=False
):
    creds = get_creds(use_service_account)
    if write_sheet_id is None:
        write_sheet_id = sheet_id

    try:
        service = build("sheets", "v4", credentials=creds)
        if shift_old:
            insert_request = {
                "insertDimension": {
                    "range": {
                        "sheetId": get_sheet_id(
                            write_sheet_id, service, range_name.split("!")[0]
                        ),
                        "dimension": "COLUMNS",
                        "startIndex": 0,
                        "endIndex": len(values[0]) + 1,
                    },
                    "inheritFromBefore": False,
                }
            }
            body = {"requests": [insert_request]}
            service.spreadsheets().batchUpdate(
                spreadsheetId=write_sheet_id, body=body
            ).execute()
        else:
            clear_request = {
                "updateCells": {
                    "range": {
                        "sheetId": get_sheet_id(
                            write_sheet_id, service, range_name.split("!")[0]
                        ),
                        "startRowIndex": 0,
                        "startColumnIndex": 0,
                        "endColumnIndex": len(values[0]) + 1,
                    },
                    "fields": "userEnteredValue",
                }
            }
            body = {"requests": [clear_request]}
            service.spreadsheets().batchUpdate(
                spreadsheetId=write_sheet_id, body=body
            ).execute()

        data = [
            {"range": range_name, "values": values},
        ]

        if user_entered:
            body = {"valueInputOption": "USER_ENTERED", "data": data}
        else:
            body = {"valueInputOption": "RAW", "data": data}

        result = (
            service.spreadsheets()
            .values()
            .batchUpdate(spreadsheetId=write_sheet_id, body=body)
            .execute()
        )
        print(f"{(result.get('totalUpdatedCells'))} cells updated.")
        return result
    except HttpError as error:
        print(f"An error occurred: {error}")
        return error


if __name__ == "__main__":
    update_values("Sheet89", [[2, 4, 5, 6, 7, 8, 9], [10, 11, 12, 13]])
