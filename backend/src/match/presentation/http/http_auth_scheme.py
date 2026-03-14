from fastapi.security import HTTPBearer

OAUTH2_SCHEME = HTTPBearer(scheme_name="JWT")
