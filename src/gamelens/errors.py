"""Domain errors exposed by the data preparation services."""


class DataQualityError(ValueError):
    """Input is unsafe or inconsistent; no database should be published."""


class IngestionError(DataQualityError):
    """CSV structure or source schema is invalid."""
