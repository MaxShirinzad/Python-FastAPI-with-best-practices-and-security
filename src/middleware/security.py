from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import html

class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # XSS protection - sanitize input data
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                json_data = await request.json()
                sanitized_data = self.sanitize_input(json_data)
                request.state.sanitized_body = sanitized_data
            except:
                request.state.sanitized_body = None
        
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        return response
    
    def sanitize_input(self, data):
        if isinstance(data, dict):
            return {k: self.sanitize_input(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self.sanitize_input(item) for item in data]
        elif isinstance(data, str):
            # Escape HTML characters to prevent XSS
            return html.escape(data)
        else:
            return data