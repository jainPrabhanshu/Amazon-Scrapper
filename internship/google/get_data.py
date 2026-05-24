from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from google.get_creds import get_creds
from settings.config import sheet_id


def get_values(range_name, read_sheet_id=None, use_service_account=False):
    if read_sheet_id is None:
        read_sheet_id = sheet_id
    creds = get_creds(use_service_account)
    # pylint: disable=maybe-no-member
    try:
        service = build("sheets", "v4", credentials=creds)

        result = (
            service.spreadsheets()
            .values()
            .get(
                spreadsheetId=read_sheet_id,
                range=range_name,
                valueRenderOption="UNFORMATTED_VALUE",  # or FORMATTED_VALUE
                majorDimension="ROWS",  # default, can also be "COLUMNS"
            )
            .execute()
        )
        # rows = result.get("values", [])
        # print(f"{len(rows)} rows retrieved")
        return result
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None
