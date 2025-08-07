from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from decimal import Decimal


class ConversionStatus(str, Enum):
    """Status of a conversion job"""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class PythonVersion(str, Enum):
    """Supported Python versions for bundling"""

    PYTHON_3_8 = "3.8"
    PYTHON_3_9 = "3.9"
    PYTHON_3_10 = "3.10"
    PYTHON_3_11 = "3.11"
    PYTHON_3_12 = "3.12"


# Persistent models (stored in database)
class ConversionProject(SQLModel, table=True):
    """A Python-to-EXE conversion project with its configuration"""

    __tablename__ = "conversion_projects"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200, description="Project name")
    script_path: str = Field(max_length=500, description="Path to the Python script")
    output_directory: str = Field(max_length=500, description="Output directory for the executable")

    # Conversion options
    python_version: PythonVersion = Field(default=PythonVersion.PYTHON_3_11)
    icon_path: Optional[str] = Field(default=None, max_length=500, description="Path to icon file")
    console_mode: bool = Field(default=True, description="Show console window")
    one_file_mode: bool = Field(default=False, description="Bundle into single executable")

    # Additional files and directories
    data_files: List[str] = Field(default=[], sa_column=Column(JSON), description="Additional data files to include")
    hidden_imports: List[str] = Field(default=[], sa_column=Column(JSON), description="Hidden imports for PyInstaller")
    exclude_modules: List[str] = Field(default=[], sa_column=Column(JSON), description="Modules to exclude")

    # Advanced options
    additional_args: List[str] = Field(
        default=[], sa_column=Column(JSON), description="Additional PyInstaller arguments"
    )
    upx_enabled: bool = Field(default=False, description="Enable UPX compression")

    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_converted_at: Optional[datetime] = Field(default=None)

    # Relationships
    conversion_jobs: List["ConversionJob"] = Relationship(back_populates="project")


class ConversionJob(SQLModel, table=True):
    """Individual conversion job execution record"""

    __tablename__ = "conversion_jobs"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="conversion_projects.id")

    # Job execution details
    status: ConversionStatus = Field(default=ConversionStatus.PENDING)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)
    duration_seconds: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=3)

    # Output information
    output_file_path: Optional[str] = Field(default=None, max_length=500)
    output_file_size_bytes: Optional[int] = Field(default=None)

    # Execution logs and errors
    stdout_log: Optional[str] = Field(default=None, description="Standard output from conversion process")
    stderr_log: Optional[str] = Field(default=None, description="Error output from conversion process")
    error_message: Optional[str] = Field(default=None, max_length=1000, description="Human-readable error message")

    # Process information
    process_id: Optional[int] = Field(default=None, description="OS process ID")
    exit_code: Optional[int] = Field(default=None, description="Process exit code")

    # Configuration snapshot at time of conversion
    config_snapshot: Dict[str, Any] = Field(
        default={}, sa_column=Column(JSON), description="Project configuration at conversion time"
    )

    # Relationships
    project: ConversionProject = Relationship(back_populates="conversion_jobs")


class ApplicationSettings(SQLModel, table=True):
    """Global application settings and preferences"""

    __tablename__ = "application_settings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)

    # UI preferences
    dark_mode_enabled: bool = Field(default=True)
    window_width: int = Field(default=1200)
    window_height: int = Field(default=800)
    window_maximized: bool = Field(default=False)

    # Default conversion settings
    default_python_version: PythonVersion = Field(default=PythonVersion.PYTHON_3_11)
    default_output_directory: str = Field(default="./dist", max_length=500)
    default_console_mode: bool = Field(default=True)
    default_one_file_mode: bool = Field(default=False)
    default_upx_enabled: bool = Field(default=False)

    # Tool paths
    pyinstaller_path: Optional[str] = Field(
        default=None, max_length=500, description="Custom PyInstaller executable path"
    )
    upx_path: Optional[str] = Field(default=None, max_length=500, description="UPX executable path")

    # Recent directories
    recent_script_directories: List[str] = Field(default=[], sa_column=Column(JSON))
    recent_output_directories: List[str] = Field(default=[], sa_column=Column(JSON))

    # Limits and cleanup
    max_conversion_history: int = Field(default=100, description="Maximum conversion jobs to keep")
    auto_cleanup_enabled: bool = Field(default=True, description="Automatically clean old conversion jobs")
    cleanup_after_days: int = Field(default=30, description="Days after which to clean up old jobs")

    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas (for validation, forms, API requests/responses)
class ConversionProjectCreate(SQLModel, table=False):
    """Schema for creating a new conversion project"""

    name: str = Field(max_length=200)
    script_path: str = Field(max_length=500)
    output_directory: str = Field(max_length=500)
    python_version: PythonVersion = Field(default=PythonVersion.PYTHON_3_11)
    icon_path: Optional[str] = Field(default=None, max_length=500)
    console_mode: bool = Field(default=True)
    one_file_mode: bool = Field(default=False)
    data_files: List[str] = Field(default=[])
    hidden_imports: List[str] = Field(default=[])
    exclude_modules: List[str] = Field(default=[])
    additional_args: List[str] = Field(default=[])
    upx_enabled: bool = Field(default=False)


class ConversionProjectUpdate(SQLModel, table=False):
    """Schema for updating an existing conversion project"""

    name: Optional[str] = Field(default=None, max_length=200)
    script_path: Optional[str] = Field(default=None, max_length=500)
    output_directory: Optional[str] = Field(default=None, max_length=500)
    python_version: Optional[PythonVersion] = Field(default=None)
    icon_path: Optional[str] = Field(default=None, max_length=500)
    console_mode: Optional[bool] = Field(default=None)
    one_file_mode: Optional[bool] = Field(default=None)
    data_files: Optional[List[str]] = Field(default=None)
    hidden_imports: Optional[List[str]] = Field(default=None)
    exclude_modules: Optional[List[str]] = Field(default=None)
    additional_args: Optional[List[str]] = Field(default=None)
    upx_enabled: Optional[bool] = Field(default=None)


class ConversionJobCreate(SQLModel, table=False):
    """Schema for creating a new conversion job"""

    project_id: int


class ConversionJobUpdate(SQLModel, table=False):
    """Schema for updating a conversion job"""

    status: Optional[ConversionStatus] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    duration_seconds: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=3)
    output_file_path: Optional[str] = Field(default=None, max_length=500)
    output_file_size_bytes: Optional[int] = Field(default=None)
    stdout_log: Optional[str] = Field(default=None)
    stderr_log: Optional[str] = Field(default=None)
    error_message: Optional[str] = Field(default=None, max_length=1000)
    process_id: Optional[int] = Field(default=None)
    exit_code: Optional[int] = Field(default=None)


class ApplicationSettingsUpdate(SQLModel, table=False):
    """Schema for updating application settings"""

    dark_mode_enabled: Optional[bool] = Field(default=None)
    window_width: Optional[int] = Field(default=None)
    window_height: Optional[int] = Field(default=None)
    window_maximized: Optional[bool] = Field(default=None)
    default_python_version: Optional[PythonVersion] = Field(default=None)
    default_output_directory: Optional[str] = Field(default=None, max_length=500)
    default_console_mode: Optional[bool] = Field(default=None)
    default_one_file_mode: Optional[bool] = Field(default=None)
    default_upx_enabled: Optional[bool] = Field(default=None)
    pyinstaller_path: Optional[str] = Field(default=None, max_length=500)
    upx_path: Optional[str] = Field(default=None, max_length=500)
    max_conversion_history: Optional[int] = Field(default=None)
    auto_cleanup_enabled: Optional[bool] = Field(default=None)
    cleanup_after_days: Optional[int] = Field(default=None)


# Response schemas
class ConversionProjectResponse(SQLModel, table=False):
    """Response schema for conversion project with computed fields"""

    id: int
    name: str
    script_path: str
    output_directory: str
    python_version: PythonVersion
    icon_path: Optional[str]
    console_mode: bool
    one_file_mode: bool
    data_files: List[str]
    hidden_imports: List[str]
    exclude_modules: List[str]
    additional_args: List[str]
    upx_enabled: bool
    created_at: str  # ISO format
    updated_at: str  # ISO format
    last_converted_at: Optional[str]  # ISO format
    total_conversions: int
    last_conversion_status: Optional[ConversionStatus]


class ConversionJobResponse(SQLModel, table=False):
    """Response schema for conversion job"""

    id: int
    project_id: int
    status: ConversionStatus
    started_at: str  # ISO format
    completed_at: Optional[str]  # ISO format
    duration_seconds: Optional[Decimal]
    output_file_path: Optional[str]
    output_file_size_bytes: Optional[int]
    error_message: Optional[str]
    exit_code: Optional[int]
    project_name: str


class ConversionSummary(SQLModel, table=False):
    """Summary statistics for conversions"""

    total_projects: int
    total_conversions: int
    successful_conversions: int
    failed_conversions: int
    average_conversion_time: Optional[Decimal]
    last_conversion_date: Optional[str]  # ISO format
