import threading

_user = threading.local()
_group = threading.local()

class UserActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _user.value = request.user
        _group.value = request.user.groups.first() if request.user.is_authenticated else None
        response = self.get_response(request)
        return response

def get_current_user():
    return getattr(_user, 'value', None)

def get_current_group():
    return getattr(_group, 'value', None)
