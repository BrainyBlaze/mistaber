import strawberry
from typing import Optional

@strawberry.type
class HealthStatus:
    status: str
    version: str = "1.0.0"

@strawberry.type
class Query:
    @strawberry.field
    def health(self) -> HealthStatus:
        return HealthStatus(status="ok")

schema = strawberry.Schema(query=Query)
