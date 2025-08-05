from flask import jsonify


def create_error_response(error_type, message, status_code):
    response = jsonify(
        {"result": False, "error_type": error_type, "error_message": message}
    )
    response.status_code = status_code
    return response
