def get_anon_id_from_request(request):
    """
    Gets and return anonymous user's UUID generated in Frontend
    """
    return request.COOKIES.get("anon_id")
