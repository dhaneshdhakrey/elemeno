from django.http import JsonResponse
from typing import Optional, Any

class HttpError:
    """
    Utility class to generate standardized JSON error responses.
    """

    @staticmethod
    def _error_response(status_code: int, message: str, details: Optional[Any] = None) -> JsonResponse:
        """
        Internal method to construct the JsonResponse.
        """
        data = {
            "status": "error",
            "code": status_code,
            "message": message
        }
        if details is not None:
            data["details"] = details
            
        return JsonResponse(data, status=status_code)

    @staticmethod
    def bad_request(message: str = "Bad Request", details: Optional[Any] = None) -> JsonResponse:
        """Returns a 400 Bad Request response."""
        return HttpError._error_response(400, message, details)

    @staticmethod
    def unauthorized(message: str = "Unauthorized", details: Optional[Any] = None) -> JsonResponse:
        """Returns a 401 Unauthorized response."""
        return HttpError._error_response(401, message, details)

    @staticmethod
    def forbidden(message: str = "Forbidden", details: Optional[Any] = None) -> JsonResponse:
        """Returns a 403 Forbidden response."""
        return HttpError._error_response(403, message, details)

    @staticmethod
    def not_found(message: str = "Not Found", details: Optional[Any] = None) -> JsonResponse:
        """Returns a 404 Not Found response."""
        return HttpError._error_response(404, message, details)

    @staticmethod
    def method_not_allowed(message: str = "Method Not Allowed", details: Optional[Any] = None) -> JsonResponse:
        """Returns a 405 Method Not Allowed response."""
        return HttpError._error_response(405, message, details)
        
    @staticmethod
    def conflict(message: str = "Conflict", details: Optional[Any] = None) -> JsonResponse:
        """Returns a 409 Conflict response."""
        return HttpError._error_response(409, message, details)

    @staticmethod
    def internal_server_error(message: str = "Internal Server Error", details: Optional[Any] = None) -> JsonResponse:
        """Returns a 500 Internal Server Error response."""
        return HttpError._error_response(500, message, details)
