from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, Field


class ReportFormat(str, Enum):
    CSV = "csv"
    XLSX = "xlsx"
    PDF = "pdf"


class ReportSection(str, Enum):
    REVIEWS = "reviews"
    COMPETITORS = "competitors"
    TRENDS = "trends"


class ReportRequest(BaseModel):
    section: ReportSection
    format: ReportFormat = ReportFormat.CSV
    date_from: date
    date_to: date
    product_id: int | None = None


class ReportInfo(BaseModel):
    id: int
    section: ReportSection
    format: ReportFormat
    date_from: date
    date_to: date
    product_id: int | None = None
    created_at: datetime
    download_url: str
