from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class ExportRequest(BaseModel):
    data: List[Dict[str, Any]]
    filename: Optional[str] = None
    format: Optional[str] = "csv"
    include_headers: bool = True
    date_format: Optional[str] = "ISO 8601"
    number_format: Optional[str] = "standard"

class ExportResponse(BaseModel):
    success: bool
    message: str
    filename: Optional[str] = None
    record_count: int
    export_format: str
    download_url: Optional[str] = None

class ExportFormat(BaseModel):
    format: str
    description: str
    mime_type: str
    file_extension: str
    suitable_for: List[str]

class ExportOptions(BaseModel):
    include_headers: bool = True
    date_format: str = "ISO 8601"
    number_format: str = "standard decimal"
    encoding: str = "UTF-8"
    delimiter: str = ","
    quote_character: str = '"'
