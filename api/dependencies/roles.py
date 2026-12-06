from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

CUSTOMER = "customer"
STAFF = "staff"
CHEF = "chef"
MANAGER = "manager"
VALID_ROLES = (CUSTOMER, STAFF, CHEF, MANAGER)

STAFF_ROLES = (STAFF, CHEF, MANAGER)
MANAGER_ROLES = (MANAGER,)

role_header = APIKeyHeader(
    name="X-User-Role",
    auto_error=False,
    scheme_name="Role",
    description="Your role: customer, staff, chef or manager. Leave empty to act as a customer.",
)


def get_current_role(role: str | None = Security(role_header)) -> str:
    if role is None or not role.strip():
        return CUSTOMER
    role = role.strip().lower()
    if role not in VALID_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Unknown role '{role}'. Valid roles: {', '.join(VALID_ROLES)}.",
        )
    return role


def require_roles(*allowed: str):
    def checker(role: str = Depends(get_current_role)) -> str:
        if role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Role '{role}' is not allowed to do this. Required role: {' or '.join(allowed)}. "
                    "In /docs click Authorize and enter your role in X-User-Role."
                ),
            )
        return role

    return checker


staff_only = require_roles(*STAFF_ROLES)
manager_only = require_roles(*MANAGER_ROLES)
