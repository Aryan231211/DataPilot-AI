import json
from pathlib import Path
from uuid import uuid4

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict
from app.services.eda_service import analyze_dataset

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.services.dataset_service import (
    load_dataset,
    profile_dataset,
)
from app.services.quality_service import analyze_data_quality
from app.services.cleaning_service import (
    generate_cleaning_recommendations,
    apply_cleaning_operations,
)
from app.services.export_service import export_cleaned_dataset
from app.services.report_service import generate_analysis_report
from app.services.pdf_report_service import generate_pdf_report
from fastapi.responses import FileResponse
class CleaningOperationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation: Literal[
        "handle_missing_values",
        "remove_duplicates",
        "trim_whitespace",
    ]
    column: str | None = None
    method: Literal[
        "median",
        "mean",
        "mode",
        "constant",
        "strip",
        "keep_first",
    ] | None = None
    value: Any = None


class CleaningRequest(BaseModel):
    operations: list[CleaningOperationRequest]

app = FastAPI(
    title="DataPilot AI",
    description="An AI-powered automated data analysis platform.",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
METADATA_FILE = UPLOAD_DIR / "dataset_metadata.json"
def save_dataset_metadata(dataset_id: str, filename: str):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    metadata = {"datasets": []}

    if METADATA_FILE.exists():
        with METADATA_FILE.open("r", encoding="utf-8") as file:
            metadata = json.load(file)

    datasets = metadata.get("datasets", [])

    datasets = [
        item for item in datasets
        if item["dataset_id"] != dataset_id
    ]

    datasets.append({
        "dataset_id": dataset_id,
        "filename": filename,
    })

    metadata["datasets"] = datasets

    with METADATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2)

MAX_FILE_SIZE = 25 * 1024 * 1024
ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
def find_dataset_file(dataset_id: str) -> Path:
    try:
        normalized_id = uuid4().hex
        from uuid import UUID
        normalized_id = UUID(dataset_id).hex
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid dataset ID.",
        )

    for extension in ALLOWED_EXTENSIONS:
        file_path = UPLOAD_DIR / f"{normalized_id}{extension}"

        if file_path.is_file():
            return file_path

    raise HTTPException(
        status_code=404,
        detail="Dataset not found. Please upload it again.",
    )

@app.get("/")
def home():
    return {
        "message": "Welcome to DataPilot AI",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "DataPilot AI",
    }


@app.post("/api/v1/datasets/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename required.")

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only CSV, XLSX and XLS files are supported.",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    saved_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"
    total_size = 0

    try:
        with saved_path.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 25 MB upload limit.",
                    )

                output.write(chunk)

        if total_size == 0:
            raise HTTPException(status_code=400, detail="File is empty.")

        df = load_dataset(str(saved_path))

        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="Dataset contains no data rows.",
            )

        profile = profile_dataset(df)
        quality_report = analyze_data_quality(df)
        eda_report = analyze_dataset(df)
        cleaning_report = generate_cleaning_recommendations(df)
        save_dataset_metadata(saved_path.stem, file.filename)

        return {
            "message": "Dataset uploaded and analyzed successfully.",
            "dataset_id": saved_path.stem,
            "filename": file.filename,
            "file_size_bytes": total_size,
            "profile": profile,
            "quality_report": quality_report,
            "eda_report": eda_report,
            "cleaning_report": cleaning_report,
        }

    except HTTPException:
        saved_path.unlink(missing_ok=True)
        raise

    except (ValueError, UnicodeDecodeError) as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=422,
            detail="Unable to read this dataset. Check that the file is valid.",
        ) from exc

    finally:
        await file.close()


@app.post("/api/v1/datasets/upload/multiple")
async def upload_multiple_datasets(files: list[UploadFile] = File(...)):
    successful_uploads = []
    failed_uploads = []

    if not files:
        raise HTTPException(
            status_code=400,
            detail="Please select at least one file.",
        )

    for file in files:
        filename = file.filename or "unnamed file"
        saved_path = None

        try:
            if not file.filename:
                raise HTTPException(
                    status_code=400,
                    detail="Filename required.",
                )

            extension = Path(filename).suffix.lower()

            if extension not in ALLOWED_EXTENSIONS:
                raise HTTPException(
                    status_code=400,
                    detail="Only CSV, XLSX and XLS files are supported.",
                )

            UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
            saved_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"
            total_size = 0

            with saved_path.open("wb") as output:
                while chunk := await file.read(1024 * 1024):
                    total_size += len(chunk)

                    if total_size > MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail="File exceeds the 25 MB upload limit.",
                        )

                    output.write(chunk)

            if total_size == 0:
                raise HTTPException(
                    status_code=400,
                    detail="File is empty.",
                )

            df = load_dataset(str(saved_path))

            if df.empty:
                raise HTTPException(
                    status_code=400,
                    detail="Dataset contains no data rows.",
                )

            profile = profile_dataset(df)
            quality_report = analyze_data_quality(df)
            eda_report = analyze_dataset(df)
            cleaning_report = generate_cleaning_recommendations(df)

            save_dataset_metadata(saved_path.stem, filename)

            successful_uploads.append({
                "message": "Dataset uploaded and analyzed successfully.",
                "dataset_id": saved_path.stem,
                "filename": filename,
                "file_size_bytes": total_size,
                "profile": profile,
                "quality_report": quality_report,
                "eda_report": eda_report,
                "cleaning_report": cleaning_report,
            })

        except HTTPException as exc:
            if saved_path:
                saved_path.unlink(missing_ok=True)

            failed_uploads.append({
                "filename": filename,
                "error": str(exc.detail),
            })

        except (ValueError, UnicodeDecodeError) as exc:
            if saved_path:
                saved_path.unlink(missing_ok=True)

            failed_uploads.append({
                "filename": filename,
                "error": str(exc),
            })

        except Exception:
            if saved_path:
                saved_path.unlink(missing_ok=True)

            failed_uploads.append({
                "filename": filename,
                "error": "Unable to read this dataset. Check that the file is valid.",
            })

        finally:
            await file.close()

    return {
        "message": "Multiple dataset upload processing completed.",
        "successful_uploads": successful_uploads,
        "failed_uploads": failed_uploads,
    }


@app.get("/api/v1/datasets")
def list_datasets():
    if not METADATA_FILE.exists():
        return []

    try:
        with METADATA_FILE.open("r", encoding="utf-8") as file:
            metadata = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to read dataset metadata.",
        ) from exc

    registered_datasets = metadata.get("datasets", [])
    results = []

    for item in registered_datasets:
        dataset_id = item.get("dataset_id")
        filename = item.get("filename")

        if not dataset_id or not filename:
            continue

        try:
            dataset_path = find_dataset_file(dataset_id)
        except HTTPException:
            continue

        df = load_dataset(str(dataset_path))

        results.append({
            "dataset_id": dataset_id,
            "filename": filename,
            "file_size_bytes": dataset_path.stat().st_size,
            "profile": profile_dataset(df),
            "quality_report": analyze_data_quality(df),
            "eda_report": analyze_dataset(df),
            "cleaning_report": generate_cleaning_recommendations(df),
        })
        return results
@app.post("/api/v1/datasets/{dataset_id}/clean")
def clean_dataset(dataset_id: str, request: CleaningRequest):
    # Locate and load the original dataset
    dataset_path = find_dataset_file(dataset_id)
    df = load_dataset(str(dataset_path))

    # Generate recommendations from the original dataset
    cleaning_report = generate_cleaning_recommendations(df)
    recommendations = cleaning_report["recommendations"]

    if not request.operations:
        raise HTTPException(
            status_code=400,
            detail="Select at least one cleaning operation.",
        )

    approved_operations = []

    # Validate every requested operation against recommendations
    for item in request.operations:
        matching_recommendation = next(
            (
                recommendation
                for recommendation in recommendations
                if recommendation["operation"] == item.operation
                and recommendation.get("column") == item.column
                and recommendation["suggested_method"] == item.method
            ),
            None,
        )

        if matching_recommendation is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid cleaning operation. "
                    "Choose an operation from the cleaning recommendations."
                ),
            )

        operation_data = {
            "operation": item.operation,
            "method": item.method,
        }

        if item.column is not None:
            operation_data["column"] = item.column

        if item.method == "constant":
            operation_data["value"] = item.value

        approved_operations.append(operation_data)

    # Apply the selected operations to a copy
    try:
        result = apply_cleaning_operations(
            df,
            approved_operations,
        )

        cleaned_df = result["cleaned_dataframe"]

        # Convert preview to JSON-safe records
        import json

        preview = json.loads(
            cleaned_df.head(20).to_json(
                orient="records",
                date_format="iso",
            )
        )

        return {
            "message": "Cleaning operations applied successfully.",
            "dataset_id": dataset_id,
            "original_rows": len(df),
            "cleaned_rows": len(cleaned_df),
            "original_columns": len(df.columns),
            "cleaned_columns": len(cleaned_df.columns),
            "applied_operations": result["applied_operations"],
            "preview": preview,
            "preview_rows": len(preview),
            "saved_to_disk": False,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

@app.post("/api/v1/datasets/{dataset_id}/export")
def export_dataset(
    dataset_id: str,
    request: CleaningRequest,
    file_format: Literal["csv", "xlsx"],
):
    # Load the original uploaded dataset
    dataset_path = find_dataset_file(dataset_id)
    df = load_dataset(str(dataset_path))

    if not request.operations:
        raise HTTPException(
            status_code=400,
            detail="Select at least one cleaning operation.",
        )

    # Validate requested operations against available recommendations
    cleaning_report = generate_cleaning_recommendations(df)
    recommendations = cleaning_report["recommendations"]

    approved_operations = []

    for item in request.operations:
        matching_recommendation = next(
            (
                recommendation
                for recommendation in recommendations
                if recommendation["operation"] == item.operation
                and recommendation.get("column") == item.column
                and recommendation["suggested_method"] == item.method
            ),
            None,
        )

        if matching_recommendation is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid cleaning operation. "
                    "Choose an operation from the cleaning recommendations."
                ),
            )

        operation_data = {
            "operation": item.operation,
            "method": item.method,
        }

        if item.column is not None:
            operation_data["column"] = item.column

        if item.method == "constant":
            operation_data["value"] = item.value

        approved_operations.append(operation_data)

    try:
        # Apply approved cleaning operations
        result = apply_cleaning_operations(
            df,
            approved_operations,
        )

        cleaned_df = result["cleaned_dataframe"]

        # Generate a unique output filename
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

        output_path = (
            PROCESSED_DIR / f"{uuid4().hex}.{file_format}"
        )

        # Export cleaned dataset
        export_cleaned_dataset(
            cleaned_df,
            output_path,
            file_format,
        )

        download_filename = (
            f"{dataset_id}_cleaned.{file_format}"
        )

        media_type = (
            "text/csv"
            if file_format == "csv"
            else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        return FileResponse(
            path=output_path,
            media_type=media_type,
            filename=download_filename,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc
@app.get("/api/v1/datasets/{dataset_id}/report")
def get_dataset_report(dataset_id: str):
    """Generate an analyst-style report for an uploaded dataset."""

    dataset_path = find_dataset_file(dataset_id)
    df = load_dataset(str(dataset_path))

    eda_report = analyze_dataset(df)
    quality_report = analyze_data_quality(df)

    report = generate_analysis_report(
        df,
        eda_report,
        quality_report,
    )

    return {
        "dataset_id": dataset_id,
        "report": report,
    }

@app.get("/api/v1/datasets/{dataset_id}/report/pdf")
def download_dataset_report_pdf(dataset_id: str):
    """Generate and download a PDF analysis report."""

    dataset_path = find_dataset_file(dataset_id)
    df = load_dataset(str(dataset_path))

    eda_report = analyze_dataset(df)
    quality_report = analyze_data_quality(df)

    report = generate_analysis_report(
        df,
        eda_report,
        quality_report,
    )

    REPORT_DIR = Path("reports")
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = REPORT_DIR / f"{uuid4().hex}_report.pdf"

    generate_pdf_report(
        report,
        str(output_path),
    )

    return FileResponse(
        path=output_path,
        media_type="application/pdf",
        filename=f"datapilot_{dataset_id}_report.pdf",
    )